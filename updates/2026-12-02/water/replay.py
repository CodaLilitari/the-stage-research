"""Replay six published aggregate observations. Python 3, standard library."""
import json
import math
from bisect import bisect_left

# Tube length (m), steady oxygen-sensitive electrical current (nA), at 1 mL/min.
# Colombo and van den Berg, Analytica Chimica Acta 377 (1998), section 3.1.
CALIBRATION = ((0.1, 2500.0), (0.5, 1500.0), (2.0, 80.0), (5.0, 60.0))
TEST = ((1.0, 270.0), (3.0, 60.0))


def fit_decay(points, fixed_floor=None):
    """Fit floor + amplitude*exp(-rate*length), minimizing squared current error."""
    lengths, currents = zip(*points)
    n = len(points)
    mean_y = sum(currents) / n

    def profile(rate):
        x = [math.exp(-rate * length) for length in lengths]
        mean_x = sum(x) / n
        xx = sum(v*v for v in x)
        if fixed_floor is None:
            # Nonnegative least squares in two variables. Examine each boundary
            # and the ordinary least-squares solution when it is feasible.
            candidates = [(mean_y, 0.0), (0.0, sum(v*y for v, y in zip(x, currents))/xx)]
            var_x = sum((v - mean_x)**2 for v in x)
            if var_x:
                a = sum((v-mean_x)*(y-mean_y) for v,y in zip(x, currents)) / var_x
                floor = mean_y - a*mean_x
                if a >= 0 and floor >= 0:
                    candidates.append((floor, a))
        else:
            a = max(0.0, sum(v*(y-fixed_floor) for v,y in zip(x, currents)) / xx)
            candidates = [(fixed_floor, a)]
        return min((sum((floor+a*v-y)**2 for v,y in zip(x, currents)), floor, a)
                   for floor, a in candidates)

    # Search the scalar rate in inverse meters, then refine the best bracket.
    grid = [10**(-3 + 5*i/200) for i in range(201)]
    i = min(range(len(grid)), key=lambda j: profile(grid[j])[0])
    lo, hi = grid[max(0, i-1)], grid[min(len(grid)-1, i+1)]
    for _ in range(70):
        u, v = (2*lo+hi)/3, (lo+2*hi)/3
        if profile(u)[0] <= profile(v)[0]:
            hi = v
        else:
            lo = u
    rate = (lo + hi)/2
    _, floor, amplitude = profile(rate)
    return lambda length: floor + amplitude*math.exp(-rate*length)


def interpolate(points, length):
    """Linearly interpolate log current between neighboring calibration lengths."""
    lengths, currents = zip(*points)
    j = bisect_left(lengths, length)
    t = (length-lengths[j-1])/(lengths[j]-lengths[j-1])
    return math.exp((1-t)*math.log(currents[j-1]) + t*math.log(currents[j]))


def replay():
    models = {"fitted_floor": fit_decay(CALIBRATION), "fixed_60_nA_floor": fit_decay(CALIBRATION, 60),
              "log_interpolation": lambda length: interpolate(CALIBRATION, length)}
    results = {}
    for name, predict in models.items():
        predictions = [predict(length) for length, _ in TEST]
        errors = [pred-obs for pred, (_, obs) in zip(predictions, TEST)]
        results[name] = {"predicted_nA": [round(v, 2) for v in predictions],
                         "mae_nA": round(sum(abs(e) for e in errors)/len(TEST), 2)}
    return {"test_lengths_m": [l for l,_ in TEST], "observed_nA": [y for _,y in TEST],
            "models": results}


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
