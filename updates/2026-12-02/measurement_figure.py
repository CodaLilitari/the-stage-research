"""Plot the two archived experiments. Call with the NLM Figure 4 JPEG,
the 190-dpi Konda PDF page 6 PNG, and the desired output PNG path.
"""
import argparse
from itertools import groupby
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from receiver_exposure import read_hour
from robot.bend_flow import phase, sample_flow


def draw(receiver_image, robot_page, output):
    with Image.open(receiver_image) as src:
        receiver = src.convert("RGB")
    with Image.open(robot_page) as src:
        if src.size != (1572, 2066):
            raise ValueError("Expected Konda PDF page 6 at 190 dpi")
        robot = src.crop((784, 1330, 1250, 1700)).convert("RGB")
    if receiver.size != (797, 337):
        raise ValueError("Expected the NLM Figure 4 JPEG")

    fig, (left, right) = plt.subplots(1, 2, figsize=(13.5, 5.5))
    fig.subplots_adjust(left=0.075, right=0.98, top=0.75, bottom=0.23, wspace=0.28)
    fig.text(0.075, 0.92, "Oxygen supply over time and through motion",
             fontsize=22, weight="bold", color="#162c40")
    fig.text(0.075, 0.852, "Two independent laboratory measurements used in the Stage research.",
             fontsize=13, color="#354a58")

    traces = [read_hour(receiver, h, 0) for h in range(24)]
    times = [h + 0.5 for h in range(24)]
    display = (("oxygenated solution", "Oxygenated solution", "#1b3449", "-"),
               ("MW carrier", "MW chitosan carrier", "#04796d", "--"),
               ("MG carrier", "MG chitosan carrier", "#ac416f", "-."))
    for key, label, color, style in display:
        y = [d[key] for d in traces]
        for i, value in enumerate(y):
            if value is None:
                y[i] = (y[i-1]+y[i+1])/2
        left.plot(times, y, style, color=color, label=label, lw=2.4)
    left.set(title="Oxygen measured beyond a dialysis membrane",
             xlabel="Elapsed time (hours)", ylabel="Receiver oxygen (mg/L)",
             xlim=(0, 24), ylim=(0, 13), xticks=range(0, 25, 4))
    left.legend(frameon=False, loc="upper right", fontsize=9)

    xs = list(range(78, 446))
    ts = [(x-76)*120/(419.5-76) for x in xs]
    q = [sample_flow(robot, x, 32) for x in xs]
    for state, members in groupby(zip(xs, ts), key=lambda pt: phase(robot, pt[0])):
        period = list(members)
        if state == "bending" and len(period) >= 4:
            right.axvspan(period[0][1], period[-1][1], facecolor="#f5d4ad")
    right.axhline(0, c="#6a7781", linewidth=1, zorder=2)
    right.plot(ts, q, color="#235c93", linewidth=2.2)
    right.set(title="Signed liquid flow through a soft robotic actuator",
              xlabel="Elapsed time (seconds)", ylabel="Measured flow (µL/min)",
              xlim=(0, 130), ylim=(-40, 110), xticks=range(0, 121, 20))
    right.text(0.98, 0.06, "Shading marks bending", transform=right.transAxes,
               ha="right", fontsize=9, color="#6a4728",
               bbox=dict(facecolor="white", alpha=.88, linewidth=0, pad=3))
    for ax in (left, right):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#d7dfe3", lw=.6)
        ax.set_axisbelow(True)
        ax.title.set_fontsize(12)
        ax.title.set_ha("left")
        ax.title.set_x(0)
    fig.text(0.075, 0.085, "Argenziano et al. (2021), Fig. 4. Hourly midpoint readings of published "
             "mean curves (three experiments).", fontsize=9, color="#465967")
    fig.text(0.075, 0.046, "Konda et al. (2019), Fig. 3i. Three bends in one published flow trace. "
             "The device measured liquid flow only.", fontsize=9, color="#465967")
    fig.savefig(output, dpi=165, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("receiver_jpeg", "robot_page_png", "output_png"):
        p.add_argument(key, type=Path)
    args = p.parse_args()
    draw(args.receiver_jpeg, args.robot_page_png, args.output_png)
