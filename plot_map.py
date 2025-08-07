import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import numpy as np
from adjustText import adjust_text

# Define telescope locations with (latitude, longitude, status)
telescopes = {
    "HESS": (-23.2718, 16.5000, "Current"),
    "MAGIC": (28.7624, -17.8922, "Current"),
    "VERITAS": (31.6750, -110.9525, "Current"),
    "FACT": (28.7624, -17.8922, "Current"),
    "CTA-South": (-24.6270, -70.4040, "Future"),
    "CTA-North": (28.7624, -17.8922, "Future"),
    "SWGO": (-23.0, -67.75, "Future"),
    "HAWC": (18.9956, -97.3086, "Current"),
    "Whipple": (31.6750, -110.9525, "Past"),
    "Durham Mark VI": (-30.317, 149.553, "Past"),
    "CANGAROO": (-31.059, 136.805, "Past"),
    "CAT": (42.500, 1.500, "Past"),
    "HEGRA": (28.7624, -17.8922, "Past"),
    "MACE": (32.7797, 78.9644, "Current"),
    "TACTIC": (24.5925, 72.7156, "Current"),
    "ASTRI Mini-Array": (28.300, -16.510, "Future"),
}

# Assign colors based on status
status_colors = {"Past": "red", "Current": "green", "Future": "blue"}

# Function to add minimal jitter for overlapping markers
def jitter(value, scale=0.05):
    return value + np.random.uniform(-scale, scale)

# Create an even larger figure with a global projection
fig, ax = plt.subplots(figsize=(20, 10), subplot_kw={"projection": ccrs.PlateCarree()})  # Increased to 20x10
ax.set_global()
ax.add_feature(cfeature.LAND, color="lightgray")
ax.add_feature(cfeature.BORDERS, linestyle=":")

# Store text objects for adjustText
texts = []

# Manual offsets for La Palma telescopes to prevent overlap
offsets = {
    "MAGIC": (0.07, 0.02),
    "FACT": (-0.08, -0.04),
    "CTA-North": (0.09, -0.02),
    "HEGRA": (-0.09, 0.05),
    "ASTRI Mini-Array": (0.05, -0.05),
}

# Plot telescope locations
for name, (lat, lon, status) in telescopes.items():
    jittered_lat = jitter(lat, scale=0.2)  # Small shifts to prevent overlap
    jittered_lon = jitter(lon, scale=0.2)

    # Apply manual label offsets for La Palma telescopes
    if name in offsets:
        jittered_lat += offsets[name][0]
        jittered_lon += offsets[name][1]

    ax.scatter(jittered_lon, jittered_lat, color=status_colors[status], label=status, 
               edgecolors="black", s=140, transform=ccrs.PlateCarree(), alpha=0.7)  # Larger markers

    text = ax.text(
        jittered_lon, jittered_lat, name, fontsize=11, ha="left", transform=ccrs.PlateCarree(),
        bbox=dict(facecolor="white", alpha=0.8, edgecolor="black", pad=1.5)  # Tighter bounding box
    )
    texts.append(text)

# Adjust text positions to minimize overlap while keeping them as close as possible
adjust_text(
    texts, ax=ax,
    expand_text=(1.005, 1.005),  # Minimal text movement
    force_text=0.05,             # Slightly stronger force to separate overlapping names
    force_points=0.02, 
    force_objects=0.02,          # Minimal movement unless necessary
    only_move={'points': 'y', 'texts': 'xy'}  # Minimal movement
)

# Remove duplicate legend entries
handles, labels = ax.get_legend_handles_labels()
unique_labels = dict(zip(labels, handles))
ax.legend(unique_labels.values(), unique_labels.keys(), title="Status", loc="lower left")

# Title
ax.set_title("Locations of Ground-Based Gamma-Ray Telescopes", fontsize=16)
plt.tight_layout()
plt.show()
