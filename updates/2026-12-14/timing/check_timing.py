"""Run offline timing checks and optionally replay the CSV tables in isolation."""
import argparse
import csv
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import math

import levels
import opposite
import interior

HERE = Path(__file__).resolve().parent
TABLES = {"levels.csv": 84, "opposite.csv": 36, "interior.csv": 63,
          "interior_directions.csv": 84}


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == TABLES[path.name]
    for row in rows:
        returned = row.get("returned", row.get("answered", row["n"]))
        assert 0 <= int(row["hits"]) <= int(returned) <= int(row["n"])
        assert bool(row["mae"]) == (int(returned) > 0)
    return rows


def check_counts():
    tables = {k: read(HERE / k) for k in TABLES}
    def counts(file, **keys):
        group = [r for r in tables[file] if all(r[k] == v for k, v in keys.items())]
        assert len(group) == 3 and {r["offset"] for r in group} == {"-1", "0", "1"}
        return sum(int(r["hits"]) for r in group)
    for direction in ["rise", "fall"]:
        assert counts("levels.csv", scenario="reference", direction=direction, method="levels") == 900
    for mode, width, expected in [("reference","70",1800), ("noise","55",1792), ("change","55",0)]:
        assert counts("opposite.csv", condition=mode, width=width, pairing="rise_fall") == expected
    assert counts("opposite.csv", condition="reference", width="70", pairing="rise_rise") == 330
    for case, expected in [("same",1800), ("change",1800), ("stale",0), ("random",1800),
                           ("noise",1567), ("positive",1796), ("directional",0)]:
        assert counts("interior.csv", case=case, method="four") == expected
    for direction, expected in [("rise",27), ("fall",4)]:
        assert counts("interior_directions.csv", case="positive", direction=direction, method="four") == expected
    for note in HERE.glob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", note.read_text(encoding="utf-8")):
            file = link.partition("#")[0]
            if file:
                assert Path(file).name == file and (HERE / file).is_file(), link
    print("Embedded checks, local file links and 267 saved rows passed basic checks.")


def replay():
    with tempfile.TemporaryDirectory(dir=HERE) as scratch:
        folder = Path(scratch)
        for script in ("levels.py", "opposite.py", "interior.py"):
            shutil.copyfile(HERE / script, folder / script)
            subprocess.run([sys.executable, "-B", script], cwd=folder, check=True,
                           stdout=subprocess.PIPE, timeout=240)
        for filename in TABLES:
            before, after = read(HERE / filename), read(folder / filename)
            for n, (saved, new) in enumerate(zip(before, after), 2):
                assert saved.keys() == new.keys()
                for key, value in saved.items():
                    if value and key in {"mae", "bias", "worst"}:
                        ok = math.isclose(float(value), float(new[key]), abs_tol=1.1e-7, rel_tol=0)
                    else:
                        ok = value == new[key]
                    assert ok, (filename, n, key, value, new[key])
            print("Reproduced", filename, len(before), "rows")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without optimization to enable assertions.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Recompute all four CSV files and compare.")
    args = parser.parse_args()
    levels.tests()
    opposite.test()
    interior.checks()
    check_counts()
    if args.full:
        replay()
