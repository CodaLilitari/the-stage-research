"""Recount the paired hydraulic diagnostic outcomes with Python's standard library."""
import csv
from collections import Counter
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read():
    fields = ["group"] + [f"{m}_{view}_{target}" for m in ("a", "b")
                         for view in ("panel", "single") for target in ("pump", "pressure")]
    with Path(__file__).with_name("outcomes.csv").open(encoding="utf-8-sig", newline="") as src:
        table = csv.DictReader(src)
        require(table.fieldnames == fields, "Unexpected columns")
        rows = list(table)
    groups = Counter(r["group"] for r in rows)
    require(groups == {g: 4 for g in "ABCDEFGHIJKL"}, "Expected 12 groups of 4 paired observations")
    for r in rows:
        require(None not in r and all(r[k] in ("0", "1") for k in fields[1:]), "Expected binary outcomes")
    return rows


def recount(rows):
    results = {}
    for model in ("a", "b"):
        wins = {}
        totals = {}
        for view in ("panel", "single"):
            pump = [int(r[f"{model}_{view}_pump"]) for r in rows]
            pressure = [int(r[f"{model}_{view}_pressure"]) for r in rows]
            joint = [a * b for a, b in zip(pump, pressure)]
            totals[view] = (sum(pump), sum(pressure), sum(joint))
            wins[view] = joint
        losses = Counter()
        for r, full, alone in zip(rows, wins["panel"], wins["single"]):
            losses[r["group"]] += full - alone
        results[model] = (totals, sum(d > 0 for d in losses.values()), wins["single"])
    overlap = Counter(zip(results["a"][2], results["b"][2]))
    return results, overlap


def main():
    rows = read()
    results, overlap = recount(rows)
    expected = {"a": ((33, 27, 22), 10), "b": ((48, 47, 47), 1)}
    print("Correct out of 48                 Pump  Pressure  Both")
    for model, (totals, drops, _) in results.items():
        require(totals["panel"] == (48, 48, 48), "Panel totals changed")
        require((totals["single"], drops) == expected[model], "Single-case totals or group count changed")
        for view, (pump, pressure, both) in totals.items():
            print(f"System {model.upper()}  {view:<21} {pump:5d} {pressure:9d} {both:5d}")
        print(f"Groups with fewer joint successes when tested alone: {drops}/12")
    require(overlap == {(1, 1): 21, (1, 0): 1, (0, 1): 26}, "Paired overlap changed")
    print("Single-case joint successes")
    for key, label in [((1, 1), "Both"), ((1, 0), "A only"), ((0, 1), "B only"), ((0, 0), "Neither")]:
        print(f"  {label:<8} {overlap[key]:2d}")
    print("All published counts verified.")


if __name__ == "__main__":
    main()
