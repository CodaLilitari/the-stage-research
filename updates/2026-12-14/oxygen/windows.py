"""Check the derived dissolved-oxygen table offline. Python 3.10+, standard library."""
import argparse
import csv
import hashlib
import math
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile


SOURCE_SHA256 = "5ec6f7048de6ce95df821b711a44ee3de9c2f2e41f1c3a97986eddc1549d6a0a"
SHEET = "Raw DO compiled + controls_File"
TABLE = Path(__file__).with_name("windows.csv")
CONTROLS = ("DI water", "PFC-free")
CARRIERS = tuple(f"TN{i}" for i in range(1, 9)) + ("BN1", "BN2")
NAMES = CARRIERS[:8] + CONTROLS + CARRIERS[8:]
WINDOWS = {"early": (0, 60), "late": (300, 600), "tail": (600, 1200), "full": (0, 1200)}
FIELDS = ("early", "peak", "late", "tail", "full", "total", "sd_integral")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integral(series, start=0, end=1200):
    """Trapezoid sum on an inclusive grid with a five-second step."""
    s = series[start // 5:end // 5 + 1]
    return 5 * math.fsum([s[0] / 2, *s[1:-1], s[-1] / 2])


def from_source(path):
    """Read the specific immutable source version only. No spreadsheet execution."""
    require(hashlib.sha256(path.read_bytes()).hexdigest() == SOURCE_SHA256,
            "The workbook does not match the cited supplement.")
    with ZipFile(path) as book:
        text = ET.fromstring(book.read("xl/sharedStrings.xml"))
        labels = ["".join(s.itertext()) for s in text.findall(".//{*}si")]
        meta = ET.fromstring(book.read("xl/workbook.xml"))
        require(meta.find(".//{*}sheet").get("name") == SHEET, "Wrong worksheet")
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
        rows = sheet.findall(".//{*}row")

    def strings(row):
        return [labels[int(c.findtext("{*}v"))] for c in row.findall("{*}c") if c.get("t") == "s"]

    require(len(rows) == 244 and strings(rows[0]) == list(NAMES), "Series changed")
    require(strings(rows[1]) == ["mean DO (mg/L)", "Std dev", "n"] * 12, "Columns changed")
    require(strings(rows[2]) == ["Time (s)"], "Time unit changed")
    values = [[float(c.findtext("{*}v")) for c in r.findall("{*}c")] for r in rows[3:]]
    for j, row in enumerate(values):
        require(len(row) == 37 and row[0] == j * 5 and row[3::3] == [3] * 12, "Time or n changed")
    result = {}
    for j, name in enumerate(NAMES):
        means = [r[3*j + 1] for r in values]
        sds = [r[3*j + 2] for r in values]
        digits = 2 if name in ("DI water", "BN2") else 6
        require(all(round(v, digits) == v for v in means), "Mean precision changed")
        require(all(v >= 0 and round(v, 6) == v for v in sds), "SD precision changed")
        row = {k: integral(means, a, b) / (b-a) for k, (a, b) in WINDOWS.items()}
        row.update(peak=max(means), total=integral(means), sd_integral=integral(sds))
        result[name] = row
    return result


def from_table():
    with TABLE.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == ["series", *FIELDS], "Table columns changed")
        records = list(reader)
    require([r["series"] for r in records] == list(NAMES), "Unexpected series")
    return {r["series"]: {k: float(r[k]) for k in FIELDS} for r in records}


def clears(data, k):
    """Conservative comparisons of recorded run areas under the stated rounding model."""
    def radius(name):
        mean_rounding = 6.0 if name in ("BN2", "DI water") else .0006
        return mean_rounding + k * (data[name]["sd_integral"] + .0006)
    high = max(data[c]["total"] + radius(c) for c in CONTROLS)
    return [s for s in CARRIERS if data[s]["total"] - radius(s) > high]


def verify(data):
    require(integral(list(range(0, 1201, 5)), 300, 600) == 135000, "Linear integral test")
    require(integral([1] * 241) == 1200, "Constant integral test")
    for row in data.values():
        require(all(math.isfinite(x) and x >= 0 for x in row.values()), "Invalid number")
        require(abs(row["full"] - row["total"] / 1200) < 5.1e-8, "Integral mismatch")
    for key, count in zip(("early", "peak", "late", "tail", "full", "total"),
                          (10, 10, 7, 7, 8, 8), strict=True):
        high = max(data[c][key] for c in CONTROLS)
        require(data["PFC-free"][key] == high, "Control ordering differs")
        above = [s for s in CARRIERS if data[s][key] > high]
        require(len(above) == count, f"Count differs for {key}")
        print(key, len(above), "of 10 above both controls")
    for k, expected in [(math.sqrt(2), ["TN3", "BN1", "BN2"]),
                        (2 / math.sqrt(3), ["TN3", "TN8", "BN1", "BN2"])]:
        require(clears(data, k) == expected, "Triplicate bound differs")
    print("Triplicate separation under either SD convention", ", ".join(clears(data, math.sqrt(2))))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, help="Optional local copy of Supplementary information 3")
    args = cli.parse_args()
    data = from_table()
    verify(data)
    if args.source:
        calculated = from_source(args.source)
        for name in NAMES:
            for field in FIELDS:
                require(abs(calculated[name][field] - data[name][field]) < 5.1e-8,
                        f"Source disagrees for {name} {field}")
        print("Source SHA-256, all 241 time points, counts and 84 derived values verified.")
