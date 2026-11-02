"""Plot measured SolidWorks sketch geometry before/after the spline correction."""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
design = json.loads((ROOT / "designs/castelli_baseline.json").read_text())
c = design["blade_chord_mm"]
t = design["blade_thickness_ratio"]
te = design["trailing_edge_thickness_mm"]
k = 0.1036 - te / (10*t*c)


def local(samples, blade):
    xy = np.asarray(samples)[:, :2] * 1000
    az = math.radians(design["blade_azimuth_offset_deg"] + blade * 360/design["blade_count"])
    pitch = math.radians(design["blade_pitch_deg"])
    radial = np.array([math.cos(az), math.sin(az)])
    tangent = np.array([-math.sin(az), math.cos(az)])
    chord = math.cos(pitch)*tangent + math.sin(pitch)*radial
    normal = -math.sin(pitch)*tangent + math.cos(pitch)*radial
    centered = xy - design["rotor_diameter_mm"]/2*radial
    return np.column_stack((centered@chord + design["pitch_axis_chord_fraction"]*c, centered@normal))


def half_thickness(x):
    u = np.clip(x/c, 0, 1)
    return 5*t*c*(0.2969*np.sqrt(u)-0.1260*u-0.3516*u**2+0.2843*u**3-k*u**4)


fig, axes = plt.subplots(3, 2, figsize=(12, 8), sharex=True, sharey=True)
x = np.linspace(0, c, 3000)
metrics = {}
for col, version in enumerate(("before", "after")):
    report = json.loads((ROOT / f"reports/castelli_{version}.json").read_text())
    metrics[version] = []
    for blade, sketch in enumerate(report["sketches"]):
        ax = axes[blade, col]
        ax.plot(x, half_thickness(x), color="#9299a4", lw=2, ls="--")
        ax.plot(x, -half_thickness(x), color="#9299a4", lw=2, ls="--")
        surface_samples = []
        for segment in sketch["segments"]:
            xy = local(segment["samples"], blade)
            ax.plot(xy[:, 0], xy[:, 1], color="#cf4e43" if col == 0 else "#167c69", lw=1.1)
            # Exclude the deliberately flat trailing-edge closing segment.
            if not np.allclose(xy[:, 0], c, atol=1e-7):
                surface_samples.extend(xy.tolist())
        points = np.asarray(surface_samples)
        err = np.abs(np.abs(points[:, 1])-half_thickness(points[:, 0]))
        metrics[version].append({"blade": blade+1, "max_sampled_ordinate_error_mm": float(err.max()),
                                 "min_chord_coordinate_mm": float(points[:,0].min()),
                                 "max_chord_coordinate_mm": float(points[:,0].max())})
        ax.set_title(f"Blade {blade+1} — {'original lines' if col == 0 else 'corrected spline'}", fontsize=11)
        ax.set_aspect("equal", adjustable="box")
        ax.grid(alpha=0.2)
        ax.set_xlim(-2, c+2)
        ax.set_ylim(-12, 12)
        if col == 0:
            ax.set_ylabel("Thickness direction (mm)")
for ax in axes[-1]:
    ax.set_xlabel("Distance from leading edge (mm)")
fig.suptitle("Actual SolidWorks blade sections, rotated into the same local view", fontsize=15)
fig.text(0.5, 0.015, "Dashed gray: requested NACA section. Colored lines: geometry read back from the saved CAD file.", ha="center", fontsize=10)
fig.tight_layout(rect=(0, 0.05, 1, 0.95))
fig.savefig(ROOT / "reports/airfoil_comparison.png", dpi=180)
(ROOT / "reports/profile_comparison.json").write_text(json.dumps(metrics, indent=2))
print(json.dumps(metrics, indent=2))
