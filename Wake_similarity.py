from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

from Results_2 import GROUPS, nominal_reynolds, wake_minimum
from Wake_development import half_width


def main(use_nominal=False):
    root = Path(__file__).resolve().parent
    by_speed = {14: ("#00836D", "^"), 17: ("#C23B22", "s"), 20: ("#004488", "o")}
    by_position = {500: ("#004488", "o"), 740: ("#B66A00", "s"), 980: ("#00836D", "^")}
    style = {
        "font.family": "serif",
        "font.serif": ["cmr10"],
        "mathtext.fontset": "cm",
        "axes.formatter.use_mathtext": True,
    }

    with mpl.rc_context(style):
        fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharex=True, sharey=True, layout="constrained")
        reference_label = r"Nominal $U_0$" if use_nominal else r"Estimated $U_{0,\mathrm{approx}}$"
        fig.suptitle(reference_label)
        profiles_by_speed = {speed: [] for speed in by_speed}
        profiles_by_position = {position: [] for position in by_position}
        for group, case in GROUPS.items():
            y, velocity = np.loadtxt(root / f"Group{group}" / "Profile.txt", usecols=(1, 2)).T
            speed = case["U0_nominal"]
            reference = speed if use_nominal else np.mean(velocity[:max(1, len(velocity) // 4)])
            order = np.argsort(y)
            y, velocity = y[order], velocity[order]
            center, minimum = wake_minimum(y, velocity)
            scale = reference - minimum
            widths = half_width(y, reference - velocity, center, scale) if scale > 0 else []
            if not widths:
                print(f"Group {group}: no positive deficit with a half-width crossing")
                continue
            eta = (y - center) / np.mean(widths)
            scaled_deficit = (reference - velocity) / scale
            position = case["x_over_d"]
            profiles_by_speed[speed].append((eta, scaled_deficit))
            profiles_by_position[position].append((eta, scaled_deficit))
            print(f"Group {group}: {len(y)} samples, {len(widths)} half-deficit crossings")

        for ax in axes:
            ax.set_axisbelow(True)
            ax.grid(axis="y", color="0.9", linewidth=0.6)
            ax.axhline(0, color="0.55", linewidth=0.8)
            ax.spines[["top", "right"]].set_visible(False)
            ax.set_xlabel(r"Scaled transverse position, $(y-y_c)/\delta$")
        axes[0].set_ylabel(r"Scaled velocity deficit, $U_d/U_s$")
        axes[0].set_title("(a) Mean by Reynolds number", loc="left")
        axes[1].set_title("(b) Mean by downstream position", loc="left")
        for ax, profiles_by_case, styles, label_for in (
            (axes[0], profiles_by_speed, by_speed, lambda speed: rf"Re={nominal_reynolds(speed):.0f}"),
            (axes[1], profiles_by_position, by_position, lambda position: rf"x/d={position}"),
        ):
            for case, (color, marker) in styles.items():
                profiles = profiles_by_case[case]
                left = max(eta[0] for eta, _ in profiles)
                right = min(eta[-1] for eta, _ in profiles)
                grid = np.linspace(left, right, 25)
                deficits = np.array([np.interp(grid, eta, deficit) for eta, deficit in profiles])
                ax.errorbar(
                    grid, deficits.mean(axis=0), yerr=deficits.std(axis=0, ddof=1),
                    color=color, marker=marker, markersize=3.5, capsize=2, errorevery=2,
                    label=rf"${label_for(case)}$ ($n={len(profiles)}$)",
                )
            ax.text(0.03, 0.06, r"Bars show $\pm 1$ SD", transform=ax.transAxes, fontsize=9)
            ax.legend(loc="upper left", frameon=False, fontsize=9)

        filename = ("cylinder_wake_profile_collapse_nominal_u0.svg" if use_nominal
                    else "cylinder_wake_profile_collapse.svg")
        output = root / "figures" / filename
        output.parent.mkdir(exist_ok=True)
        fig.savefig(output, facecolor="white", bbox_inches="tight", pad_inches=0.08)


if __name__ == "__main__":
    main()
    main(use_nominal=True)
