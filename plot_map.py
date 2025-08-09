import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import cartopy.crs as ccrs
import cartopy.feature as cfeature


# ---------------------------------
# Config (tweak to taste)
# ---------------------------------

STATUS_COLORS = {
    "Past": "tab:red",
    "Current": "tab:green",
    "Future": "#00336A", # ECAP-Logo blue
}

# Start radius for label placement in degrees (before any nudging)
INITIAL_LABEL_RADIUS_DEG = 20

# If you enable the min-distance step below, this is the leader length in pixels
MIN_MARKER_LABEL_DIST_PX = 200

# Keep labels inside the axes by at least this many pixels
FRAME_PADDING_PX = 8

# For sites that share identical coordinates, spread them a tiny bit (degrees)
COINCIDENT_SPREAD_DEG = 0.8


# ---------------------------------
# Data
# name -> (lat, lon, status, angle_deg)
# angle defines the initial label direction; 0° = North, 90° = West, etc.
# ---------------------------------

TELESCOPES = {
    "H.E.S.S.": (-23.2718, 16.5000, "Current", 90),
    "MAGIC": (28.7624, -17.8922, "Current", 30),
    "VERITAS": (31.6750, -110.9525, "Current", 130),
    "FACT": (28.7624, -17.8922, "Current", 70),
    "CTA-South": (-24.6270, -70.4040, "Future", 90),
    "CTA-North": (28.7624, -17.8922, "Future", 120),
    "SWGO": (-23.0, -67.75, "Future", 315),
    "HAWC": (18.9956, -97.3086, "Current", 140),
    "Whipple": (31.6750, -110.9525, "Past", 90),
    "Durham Mark VI": (-30.317, 149.553, "Past", 330),
    "CANGAROO": (-31.059, 136.805, "Past", 180),
    "CAT": (42.500, 1.500, "Past", 0),
    "HEGRA": (28.7624, -17.8922, "Past", 90),
    "MACE": (32.7797, 78.9644, "Current", 300),
    "TACTIC": (24.5925, 72.7156, "Current", 160),
    "GT-48": (44.957813, 34.109547, "Past", 310),
    "ASTRI Mini-Array": (28.300, -16.510, "Future", 240),
    "LHAASO": (28.931171, 99.798431, "Current", 280),
    "TibetAS-gamma": (30.11, 90.53, "Current", 180),
    "ALPACA": ( -16.35, -68.13, "Current", 80),
}

# ---------------------------------
# Main
# ---------------------------------

# Basic map setup (you can change the projection if you like)
MAP_CRS = ccrs.Robinson()

# Setup for provided coordinates (lat/lon)
DATA_CRS = ccrs.PlateCarree()

fig, ax = plt.subplots(figsize=(20, 10), subplot_kw={"projection": MAP_CRS})

# Pretty things up a bit
ax.set_global()

# Set colors of ocean, land, and borders
ax.add_feature(cfeature.OCEAN, color="#59A5F6", zorder=0)
ax.add_feature(cfeature.LAND, color="lightgray", zorder=1)
ax.add_feature(cfeature.BORDERS, linestyle="-", linewidth=0.7, zorder=2)

# Add gridlines with labels (if you want them, I don't :)
# ax.gridlines(draw_labels=True, dms=False, x_inline=False, y_inline=False)


# Draw markers and create plain text labels first (no arrows yet)
texts = []

# Plot each location and create text label
for name, (lat, lon, status, angle) in TELESCOPES.items():


    # Plot location marker
    ax.scatter(
        lon,
        lat,
        color=STATUS_COLORS[status],
        edgecolors="white",
        s=100,
        alpha=0.95,
        transform=DATA_CRS,
        zorder=5,
    )

    
    # Initial label position from angle (0°=N, 90°=W, ...).
    phi = np.deg2rad(angle + 90.0)
    
    tx = lon + INITIAL_LABEL_RADIUS_DEG * np.cos(phi)
    ty = lat + COINCIDENT_SPREAD_DEG + INITIAL_LABEL_RADIUS_DEG * np.sin(phi)

    # Add the annotation
    ax.annotate(
        name,
        xy=(lon, lat), # location of the telescope
        xycoords=DATA_CRS,
        xytext=(tx, ty), # initial label position
        textcoords=DATA_CRS,
        fontsize=11,
        fontweight="bold",
        color="white",
        bbox=dict(  # Add a box around the label
            boxstyle="round,pad=0.3",
            facecolor=STATUS_COLORS[status],
            edgecolor="white",
            alpha=0.95,
        ),
        arrowprops=dict( # Set arrow properties
            arrowstyle="->",
            lw=1.2,
            color="white",
            connectionstyle="arc3,rad=0.14",
            shrinkA=0,
            shrinkB=0,
        ),
        ha="center",
        va="center",
        zorder=6,
    )
    
# Legend (fixed order, no duplicates)
legend_handles = [
    Line2D(
        [0],
        [0],
        marker="o",
        color="w",
        label=lab,
        markerfacecolor=STATUS_COLORS[lab],
        markeredgecolor="black",
        markersize=10,
    )
    for lab in ("Current", "Future", "Past")
]
ax.legend(
    legend_handles,
    ["Current", "Future", "Past"],
    title="Status",
    loc="center left",
    fontsize=12,
)
# You can comment in if you want the title
# ax.set_title(
#     "Locations of Ground-Based Gamma-Ray Telescopes",
#     fontsize=20,
#     pad=20,
# )

# Save first (layout already finalized), then show
plt.tight_layout()
plt.savefig("media/gamma_ray_telescopes_map.png", dpi=300, bbox_inches="tight")
plt.savefig("media/gamma_ray_telescopes_map.pdf", bbox_inches="tight")
plt.show()
