"""Approximate area under three published receiver curves using hourly midpoints.

Input: the NLM 797 x 337 JPEG for PMC7919482, Figure 4, as linked in REPRODUCING.md.
Each midpoint lies between the published symbols and their vertical SD bars.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from statistics import median
from PIL import Image

SOURCE_SHA = "60b0d8e4c8408e7b099892d86b594d70dac2aace2dab17bf9c7ccae54744c3bd"


def read_hour(image, hour, shift):
    x = round(71.5 + (hour + 0.5) * (530.5 - 71.5) / 24) + shift
    ys = {"oxygenated solution": [], "MW carrier": [], "MG carrier": []}
    for y in range(25, 267):
        r, g, b = image.getpixel((x, y))
        if max(r, g, b) < 95 and max(r, g, b) - min(r, g, b) < 40:
            ys["oxygenated solution"].append(y)
        if g - r > 45 and g - b > 8 and g > 90:
            ys["MW carrier"].append(y)
        if r - g > 50 and b - g > 50 and r > 110:
            ys["MG carrier"].append(y)
    return {label: (267 - median(rows)) * 15 / 252 if rows else None
            for label, rows in ys.items()}


def exposure(image, shift):
    samples = [read_hour(image, hour, shift) for hour in range(24)]
    for label in samples[0]:
        values = [sample[label] for sample in samples]
        # At a curve crossing a dark marker can obscure a color. Interpolate
        # isolated missing pixels only. The hourly curves are piecewise lines.
        missing = [i for i, v in enumerate(values) if v is None]
        for i in missing:
            if i == 0 or i == 23 or i-1 in missing or i+1 in missing:
                raise ValueError(f"Cannot interpolate {label} at hour {i+0.5}")
            values[i] = (values[i-1] + values[i+1]) / 2
        yield label, {t: sum(values[:t]) for t in (4, 8, 12, 24)}, missing


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jpeg", type=Path)
    path = parser.parse_args().jpeg
    if sha256(path.read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError("Use the unmodified NLM figure")
    with Image.open(path) as original:
        image = original.convert("RGB")
    for offset in (0, -1, 1):
        for name, estimates, missing in exposure(image, offset):
            print(offset, name, {t: round(y, 1) for t, y in estimates.items()},
                  "interpolated hours", [i + 0.5 for i in missing])
