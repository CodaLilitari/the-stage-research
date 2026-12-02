"""Read signed flow and commanded phases from Konda et al. (2019), Figure 3i.

Render PDF page 6 with pdftoppm -f 6 -l 6 -r 190 -png before calling this
script on the PNG. The coordinates apply to the German National Library PDF.
"""
import argparse
from itertools import groupby
from pathlib import Path
from statistics import median
from PIL import Image


def sample_flow(im, x, blue_contrast):
    rows = []
    for y in range(35, 330):
        r, g, b = im.getpixel((x, y))
        if r < 135 and g < 135 and b-g > blue_contrast:
            rows.append(y)
    return (252.5 - median(rows)) / 2.005 if rows else None


def phase(im, x):
    colors = [im.getpixel((x, y)) for y in range(95, 161)]
    red_minus_blue = median(r-b for r, g, b in colors)
    if red_minus_blue > 28:
        return "bending"
    if red_minus_blue < -22:
        return "recovery"
    return "rest"


def inspect(im, threshold):
    rows = [(x, phase(im, x), sample_flow(im, x, threshold)) for x in range(78, 446)]
    missing = sum(flow is None for x, p, flow in rows)
    if missing:
        raise ValueError(f"Missing flow in {missing} image columns")
    # One column represents dt s. Q is in microlitres per minute.
    dt = 120 / (419.5-76)
    for p, chunk in groupby(rows, key=lambda row: row[1]):
        run = list(chunk)
        if len(run) < 4:
            continue  # mixed colors in a boundary column
        q = [r[2] for r in run]
        time0 = (run[0][0]-76)*dt
        print(f"{p:8} start {time0:5.1f} s; duration {len(q)*dt:4.1f} s; "
              f"min {min(q):5.1f}, max {max(q):5.1f}, mean {sum(q)/len(q):5.1f} uL/min; "
              f"negative {sum(v<0 for v in q)*dt:4.1f} s; "
              f"signed area {sum(q)*dt/60:5.2f} uL")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("png", type=Path)
    parser.add_argument("--threshold", type=int, default=32)
    args = parser.parse_args()
    with Image.open(args.png) as source:
        if source.size != (1572, 2066):
            raise ValueError("Expected the 190 dpi page from the linked German National Library copy")
        panel = source.crop((784, 1330, 1250, 1700)).convert("RGB")
    inspect(panel, args.threshold)
