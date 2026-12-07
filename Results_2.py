from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import AutoMinorLocator

# Nominal run conditions. Verify the repeated Group 7 and 10 setting from the lab notes.
GROUPS = {
    1: {"U0_nominal": 20.0, "x_over_d": 500},
    2: {"U0_nominal": 20.0, "x_over_d": 740},
    3: {"U0_nominal": 20.0, "x_over_d": 980},
    4: {"U0_nominal": 17.0, "x_over_d": 500},
    5: {"U0_nominal": 17.0, "x_over_d": 740},
    6: {"U0_nominal": 17.0, "x_over_d": 980},
    7: {"U0_nominal": 14.0, "x_over_d": 500},
    8: {"U0_nominal": 14.0, "x_over_d": 740},
    9: {"U0_nominal": 14.0, "x_over_d": 980},
    10: {"U0_nominal": 14.0, "x_over_d": 500},  # same condition as group 7; verify if intentional
}


def wake_minimum(y_mm, velocity):
    index = np.argmin(velocity)
    center_mm = y_mm[index]
    minimum = velocity[index]
    if index == 0 or index == len(y_mm) - 1:
        return center_mm, minimum

    offsets = y_mm[index - 1:index + 2] - center_mm
    if np.any(np.diff(offsets) <= 0):
        return center_mm, minimum

    a, b, c = np.polyfit(offsets, velocity[index - 1:index + 2], 2)
    if a > 0:
        vertex = -b / (2 * a)
        if offsets[0] <= vertex <= offsets[-1]:
            return center_mm + vertex, np.polyval((a, b, c), vertex)
    return center_mm, minimum


def nominal_reynolds(speed):
    temperature = 296.15
    viscosity = 1.716e-5 * (temperature / 273.15) ** 1.5 * (273.15 + 110.4) / (temperature + 110.4)
    return round(1.175 * speed * 0.003 / viscosity, -1)


def main(output_path=None, use_approx=False):
    profile_dir = Path(__file__).resolve().parent
    speeds = sorted({case["U0_nominal"] for case in GROUPS.values()})
    stations = sorted({case["x_over_d"] for case in GROUPS.values()})
    group_styles = {
        1: ("#004488", "o"),
        2: ("#B66A00", "s"),
        3: ("#00836D", "^"),
        4: ("#C23B22", "D"),
        5: ("#3B83B6", "v"),
        6: ("#AD4074", "P"),
        7: ("#343A40", "X"),
        8: ("#727D16", "<"),
        9: ("#794520", ">"),
        10: ("#783C9E", "*"),
    }
    theory_styles = {
        20.0: ("0.28", (0, (6, 2))),
        17.0: ("0.49", (0, (2, 2))),
        14.0: ("0.37", (0, (5, 2, 1, 2))),
    }

    figure_style = {
        "font.family": "serif",
        "font.serif": ["cmr10"],
        "mathtext.fontset": "cm",
        "axes.formatter.use_mathtext": True,
        "font.size": 11,
        "axes.titlesize": 13,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "0.35",
        "axes.linewidth": 0.8,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "legend.frameon": False,
    }
    with mpl.rc_context(figure_style):
        fig, panels = plt.subplot_mosaic(
            [["profiles", "decay"], ["groups", "fits"]],
            figsize=(11, 4.8),
            height_ratios=(1, 0.35),
            layout="constrained",
        )
        profile_ax = panels["profiles"]
        decay_ax = panels["decay"]
        for ax in (profile_ax, decay_ax):
            ax.set_axisbelow(True)
            ax.grid(axis="y", color="0.9", linewidth=0.6)
            ax.axhline(0, color="0.55", linewidth=0.8)
            ax.tick_params(direction="out", color="0.35")

        reference = r"U_{0,\mathrm{approx}}" if use_approx else "U_0"
        reference_name = "estimated" if use_approx else "nominal"
        profile_ax.set(
            xlabel=r"Position from wake center, $y-y_c$ (mm)",
            ylabel=rf"$U_d/{reference}$",
        )
        profile_ax.set_title(rf"(a) Profiles with {reference_name} ${reference}$", loc="left")
        profile_ax.axvline(0, color="0.55", linewidth=0.8, linestyle=":")
        profile_ax.xaxis.set_minor_locator(AutoMinorLocator())

        decay_points = {speed: [] for speed in speeds}
        print("Group   Nominal U0   x/d   yc (mm)   U0 approx  U(center)   Us (m/s)")
        for group_id, case in GROUPS.items():
            data = np.loadtxt(profile_dir / f"Group{group_id}" / "Profile.txt", ndmin=2)
            y_mm = data[:, 1]
            velocity = data[:, 2]
            order = np.argsort(y_mm)
            y_center_mm, center_velocity = wake_minimum(y_mm[order], velocity[order])
            speed = case["U0_nominal"]
            station = case["x_over_d"]
            quarter_count = max(1, len(velocity) // 4)
            freestream = np.mean(velocity[:quarter_count])
            reference_speed = freestream if use_approx else speed
            velocity_scale = reference_speed - center_velocity
            decay_points[speed].append((station, velocity_scale))
            print(
                f"{group_id:5d}   {speed:8.1f}   {station:3d}   {y_center_mm:7.3f}"
                f"   {freestream:8.4f}   {center_velocity:9.4f}   {velocity_scale:8.4f}"
            )

            own_group = group_id == 10
            color, marker = group_styles[group_id]
            profile_style = dict(
                color=color,
                linewidth=1.8 if own_group else 1.05,
                marker=marker,
                markersize=8 if own_group else 4.5,
                markeredgecolor="white",
                markeredgewidth=0.35,
                zorder=4 if own_group else 3,
                label=rf"Group {group_id} ($Re={nominal_reynolds(speed):.0f}$)",
            )
            centered_y = y_mm[order] - y_center_mm
            profile_ax.plot(centered_y, (reference_speed - velocity[order]) / reference_speed, **profile_style)

            decay_ax.scatter(
                station,
                velocity_scale,
                edgecolors="white",
                facecolors=color,
                marker=marker,
                s=135 if own_group else 48,
                linewidths=0.7,
                zorder=4 if own_group else 3,
            )
            if own_group:
                decay_ax.annotate(
                    "Group 10",
                    (station, velocity_scale),
                    xytext=(8, -8),
                    textcoords="offset points",
                    va="center",
                    color=color,
                )

        # Fit only the amplitude of the inverse-square-root reference,
        # using x0 = 0 and positive measured deficits.
        theory_stations = np.linspace(stations[0], stations[-1], 200)
        for speed, points in decay_points.items():
            measured_stations, measured_scales = np.asarray(points).T
            positive = measured_scales > 0
            if not positive.any():
                continue
            basis = 1 / np.sqrt(measured_stations[positive])
            amplitude = np.dot(basis, measured_scales[positive]) / np.dot(basis, basis)
            shade, dash = theory_styles[speed]
            decay_ax.plot(
                theory_stations,
                amplitude / np.sqrt(theory_stations),
                color=shade,
                linestyle=dash,
                linewidth=1.4,
                label=rf"$Re={nominal_reynolds(speed):.0f}$",
            )

        decay_ax.set(
            xlabel=r"Downstream position, $x/d$",
            ylabel=r"Centerline deficit, $U_s$ (m/s)",
            xticks=stations,
        )
        decay_ax.set_title("(b) Centerline deficit decay", loc="left")
        decay_ax.margins(x=0.09)

        # A shared key maps the group markers in both panels.
        group_key = panels["groups"]
        group_key.set_axis_off()
        group_handles, group_labels = profile_ax.get_legend_handles_labels()
        group_order = sorted(range(len(GROUPS)), key=lambda index: GROUPS[index + 1]["U0_nominal"])
        group_key.legend(
            [group_handles[i] for i in group_order], [group_labels[i] for i in group_order],
            ncol=3, loc="upper left", fontsize=8,
            borderaxespad=0, columnspacing=1.2,
        )
        fit_key = panels["fits"]
        fit_key.set_axis_off()
        fit_handles, fit_labels = decay_ax.get_legend_handles_labels()
        fit_key.legend(
            fit_handles, fit_labels, ncol=3, loc="upper left", fontsize=9,
            borderaxespad=0, columnspacing=1.2,
            title=r"Fits to positive deficits with $x_0=0$",
        )
        if output_path is None:
            plt.show()
        else:
            fig.savefig(output_path, facecolor="white", bbox_inches="tight", pad_inches=0.08)


if __name__ == "__main__":
    from argparse import ArgumentParser

    parser = ArgumentParser()
    parser.add_argument("--save", type=Path, help="Save the figure, e.g. --save wake.pdf")
    parser.add_argument("--approx", action="store_true", help="Use the first-quarter mean velocity")
    args = parser.parse_args()
    main(args.save, use_approx=args.approx)
