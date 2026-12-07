#%%
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

#%%



CYLINDER_DIAMETER_M = 0.003  # d = 3 mm, as stated in the report draft

# Nominal conditions supplied by the user. x/d is converted to x in metres.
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

# Number of groups
N_GROUPS = 10

# Store the centreline positions
centerlines = []

# Store the profiles
profiles = []


import numpy as np
import matplotlib.pyplot as plt

# Experimental conditions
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
    10: {"U0_nominal": 14.0, "x_over_d": 500},
}

# Cylinder diameter (mm)
d = 3.0

# Store profiles and centreline positions
profiles = []
centerlines = []

# Process each group
for i in range(1, N_GROUPS + 1):

    # Read data
    data = np.loadtxt(f"group{i}/profile.txt")

    y = data[:, 1]  # Transverse position (mm)
    U = data[:, 2]  # Mean velocity (m/s)

    # Find the wake centreline
    min_index = np.argmin(U)
    y_center = y[min_index]
    centerlines.append(y_center)

    # Find the maximum velocity for this group
    U_max = np.max(U)

    # Normalise the coordinates and velocity
    y_normalised = (y - y_center) / d
    U_normalised = U / U_max

    profiles.append((y_normalised, U_normalised))

    print(f"Group {i}: yc = {y_center:.3f} mm, Umax = {U_max:.3f} m/s")

# Calculate average centreline
y_mean = np.mean(centerlines)
print("--------------------------------")
print(f"Average centreline = {y_mean:.3f} mm")

# Plot all normalised profiles
plt.figure(figsize=(10, 6))

for i, (y_norm, U_norm) in enumerate(profiles, start=1):
    plt.plot(y_norm, U_norm, 'o-', markersize=3,
             label=f"Group {i}")

# Centre zero on the horizontal axis
max_y = max(np.max(np.abs(y)) for y, U in profiles)
plt.xlim(-max_y, max_y)

# Reference lines
#plt.axvline(0, color='black', linestyle='--', linewidth=1)
#plt.axhline(1, color='grey', linestyle=':', linewidth=1)

# Labels and formatting
plt.xlabel(r"Normalised transverse position $(y-y_c)/d$")
plt.ylabel(r"Normalised mean velocity $U/U_{\max}$")
plt.title("Normalised mean velocity profiles - All groups")

plt.grid(True, linestyle="--", alpha=0.5)
plt.legend()
plt.tight_layout()

plt.savefig("Normalised_mean_velocity_profiles.png", dpi=300)
plt.show()
