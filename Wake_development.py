from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

from Results_2 import GROUPS, nominal_reynolds, wake_minimum


def half_width(y, deficit, center, scale):
    """Interpolate the nearest half-deficit crossing on each sampled side."""
    distances = []
    for side in (-1, 1):
        on_side = side * (y - center) > 0
        distance = side * (y[on_side] - center)
        order = np.argsort(distance)
        distance = np.r_[0, distance[order]]
        values = np.r_[scale, deficit[on_side][order]]
        crossings = np.flatnonzero(values[1:] <= scale / 2)
        if crossings.size:
            i = crossings[0]
            fraction = (values[i] - scale / 2) / (values[i] - values[i + 1])
            distances.append(distance[i] + fraction * (distance[i + 1] - distance[i]))
    return distances


def main(use_nominal=False):
    root = Path(__file__).resolve().parent
    diameter_mm = 3.0
    styles = {14: ("#00836D", "^"), 17: ("#C23B22", "s"), 20: ("#004488", "o")}
    results = {speed: [] for speed in styles}

    print("Group  x/d   U0 used      Us   delta (mm)  Crossings")
    for group, case in GROUPS.items():
        speed = case["U0_nominal"]
        station = case["x_over_d"]
        y, velocity = np.loadtxt(root / f"Group{group}" / "Profile.txt", usecols=(1, 2)).T
        outer = velocity[:max(1, len(velocity) // 4)]
        reference = speed if use_nominal else np.mean(outer)
        order = np.argsort(y)
        center, minimum = wake_minimum(y[order], velocity[order])
        scale = reference - minimum
        widths = half_width(y, reference - velocity, center, scale) if scale > 0 else []
        width = np.mean(widths) if widths else np.nan
        crossings = len(widths)
        ratio = (reference / scale) ** 2 if scale > 0 else np.nan
        results[speed].append((station, ratio, (width / diameter_mm) ** 2, group))
        print(f"{group:5d} {station:4d} {reference:10.4f} {scale:7.4f} {width:8.3f} {crossings:10d}")

    style = {"font.family": "serif", "font.serif": ["cmr10"], "mathtext.fontset": "cm",
             "axes.formatter.use_mathtext": True}
    with mpl.rc_context(style):
        fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharex=True, layout="constrained")
        for column, ax in enumerate(axes, start=1):
            ax.set_axisbelow(True)
            ax.grid(axis="y", color="0.9")
            ax.spines[["top", "right"]].set_visible(False)
            for speed, rows in results.items():
                color, marker = styles[speed]
                reynolds = nominal_reynolds(speed)
                ax.scatter([], [], color=color, marker=marker, label=rf"$Re = {reynolds:.0f}$")
                by_station = {}
                for station, decay, spreading, group in rows:
                    value = decay if column == 1 else spreading
                    if not np.isfinite(value):
                        continue
                    by_station.setdefault(station, []).append(value)
                    ax.scatter(
                        station, value, marker="*" if group == 10 else marker,
                        s=95 if group == 10 else 42, edgecolors=color,
                        facecolors=color,
                        zorder=3,
                    )
                if len(by_station) >= 2:
                    x = np.array(sorted(by_station))
                    values = [np.mean(by_station[station]) for station in x]
                    slope, intercept = np.polyfit(x, values, 1)
                    ax.plot(x, slope * x + intercept, color=color, linestyle="--")
                    print(f"Panel {column}, Re={reynolds:.0f}: slope={slope:.5g}, x0/d={-intercept / slope:.1f}")

        axes[0].set_title("(a) Centerline deficit decay", loc="left")
        axes[0].set_ylabel(r"$(U_0/U_s)^2$" if use_nominal else r"$(U_{0,\mathrm{approx}}/U_s)^2$")
        axes[0].set_xlabel(r"Downstream position, $x/d$")
        axes[1].set_title("(b) Wake spreading", loc="left")
        axes[1].set(xlabel=r"Downstream position, $x/d$", ylabel=r"$(\delta/d)^2$", xticks=[500, 740, 980])
        axes[0].legend(loc="upper left", frameon=False, ncol=3, fontsize=9)
        fig.supxlabel("Star: Group 10.", fontsize=9)
        filename = "cylinder_wake_streamwise_nominal_u0.svg" if use_nominal else "cylinder_wake_streamwise_development.svg"
        output = root / "figures" / filename
        output.parent.mkdir(exist_ok=True)
        fig.savefig(output, facecolor="white", bbox_inches="tight", pad_inches=0.08)


if __name__ == "__main__":
    main()
    main(use_nominal=True)
