#%%
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

#%%

DATA_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = DATA_DIR / "wake_results"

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

PROFILE_FILES = {
    1:"Data_HT2026/Group1/Profile.txt"
    2:"Data_HT2026/Group2/Profile.txt"
    3:"Data_HT2026/Group3/Profile.txt"
    4:"Data_HT2026/Group4/Profile.txt"
    5:"Data_HT2026/Group5/Profile.txt"
    6:"Data_HT2026/Group6/Profile.txt"
    7:"Data_HT2026/Group7/Profile.txt"
    8:"Data_HT2026/Group8/Profile.txt"
    9:"Data_HT2026/Group9/Profile.txt"
    10:"Data_HT2026/Group10/Profile.txt"
}