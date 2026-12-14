"""Offline arithmetic from aggregate counts plus an exact monotone-ramp calculation."""
from fractions import Fraction as F

# Timely hits, objects helped vs silence, all alarms, off-label alarms, static alarms.
COUNTS = {
    "Mean change": (0, 0, 32, 29, 9),
    "Mean and spread": (0, 0, 0, 0, 0),
    "Common motion removal": (0, 0, 45, 41, 5),
    "Direction and persistence": (9, 7, 102, 60, 7),
    "Adaptive time bands": (0, 0, 11, 11, 3),
    "Recovery and movement": (1, 1, 30, 29, 4),
}
OFF_SECONDS, STATIC_SECONDS = 406.750916659, 105.065625102

# Sums of squared errors for one object with 9 windows and 15 with 12 each.
ERRORS = {"Mean": (0.934074, 34.629897), "Four lookbacks": (0.841281, 15.288185)}


def check(condition):
    if not condition:
        raise ValueError("Published comparison failed")


def reachy():
    print("Detector                     Hits  Objects   Off/min  Static/min  Timely/alarms")
    for name, (hits, objects, alarms, off, static) in COUNTS.items():
        check(0 <= objects <= min(hits, 16) and hits <= 63 and hits + off <= alarms)
        precision = f"{hits/alarms:.2%}" if alarms else "undefined"
        print(f"{name:27} {hits:2}/63   {objects:2}/16     {60*off/OFF_SECONDS:5.2f}"
              f"       {60*static/STATIC_SECONDS:5.2f}  {precision:>12}")
    hits, objects, alarms, off, static = COUNTS["Direction and persistence"]
    check(hits == 9 and objects == 7 and alarms - off - hits == 33)
    check(round(60 * static / STATIC_SECONDS, 2) == 4 and round(60 * off / OFF_SECONDS, 2) == 8.85)
    print("Brier scores on 189 selected windows per view")
    for name, (short, full) in ERRORS.items():
        brier = (short / 9 + full / 12) / 16
        check(round(brier, 4) == {"Mean": 0.1869, "Four lookbacks": 0.0855}[name])
        print(f"  {name:16} {brier:.4f}")
    print(f"  Constant 1/3     {2/9:.4f}")


def pads():
    print(f"Paired force alarms in simulated faults: {20000 + 19964} / {2 * 20000}")
    print("Delay (ms), error (mm), strict limit (mm), phases before / by 50 ms")
    # With monotone separation only the latest available sample matters.
    # Compute the physical margin in exact fractions of a mm. All times below are us.
    for delay, error, before, by in [(10, 100, 1000, 1000), (20, 100, 0, 0), (30, 50, 923, 924)]:
        def advance(time_us):
            return min(F(3, 10), F(13, 2) * F(time_us - delay * 1000, 1000000))

        def certain(time_us):
            return advance(time_us) > 2 * F(error, 1000)

        # Arrivals recur every 5000 us. Only phase zero has one exactly at 50000 us.
        strict = sum(certain(45000 + phase) for phase in range(0, 5000, 5))
        inclusive = strict - certain(45000) + certain(50000)
        check((strict, inclusive) == (before, by))
        print(f"  {delay:2}  {error/1000:.2f}  {float(advance(45000)/2):.5f}  {strict} / {inclusive}")


if __name__ == "__main__":
    reachy()
    pads()
