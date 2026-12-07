"""Plot a saved run with limit lines.

Usage:
    python plot.py                       -> data/engine_data_normal.csv
    python plot.py data/engine_data_oil_leak.csv
"""
import sys
import pandas as pd
import matplotlib.pyplot as plt  # pyright: ignore[reportMissingModuleSource]
from limits import LIMITS

path = sys.argv[1] if len(sys.argv) > 1 else "data/engine_data_normal.csv"
df = pd.read_csv(path)

fig, axes = plt.subplots(5, 1, figsize=(10, 11), sharex=True)

panels = [
    ("rpm", "RPM", [("rpm_max_cont", "max continuous"), ("rpm_max", "max")]),
    ("cht", "CHT (C)", [("cht_max", "max")]),
    ("oil_temp", "Oil temp (C)", [("oil_temp_max", "max"), ("oil_temp_min", "min")]),
    ("oil_press", "Oil pressure (bar)", [("oil_press_min", "min"), ("oil_press_normal_low", "normal low")]),
    ("fuel_flow", "Fuel flow (L/h)", []),
]

fault_rows = df[df["fault_label"] != "none"]
for ax, (col, label, limits) in zip(axes, panels):
    ax.plot(df["time"], df[col], linewidth=1)
    for key, name in limits:
        ax.axhline(LIMITS[key], linestyle="--", color="red", linewidth=0.8)
    if not fault_rows.empty:
        ax.axvspan(fault_rows["time"].min(), df["time"].max(), alpha=0.1, color="orange")
    ax.set_ylabel(label)

axes[-1].set_xlabel("Time (s)")
plt.suptitle(path)
plt.tight_layout()
plt.show()