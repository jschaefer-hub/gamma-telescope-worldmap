
from collections import defaultdict
from typing import Dict, List, Tuple

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import cartopy.crs as ccrs
import cartopy.feature as cfeature


# ---------------------------
# CONFIG
# ---------------------------

# Legend/status colors
STATUS_COLORS: Dict[str, str] = {
    "Past": "red",
    "Current": "green",
    "Future": "blue",
}

# Initial radial offset (degrees) used for labels (before optimization)
INITIAL_LABEL_RADIUS_DEG: float = 20

# Pixel-based minimum distance from marker to label center
MIN_MARKER_LABEL_DIST_PX: int = 200

# Padding (pixels) to keep labels inside the axes frame
FRAME_PADDING_PX: int = 8

# Radial spread (degrees) to gently separate telescopes with identical coordinates
COINCIDENT_SPREAD_DEG: float = 0.8


# ---------------------------
# DATA
# ---------------------------

# name: (lat, lon, status, initial angle in degrees for the label offset)
TELESCOPES: Dict[str, Tuple[float, float, str, float]] = {
    "H.E.S.S.": (-23.2718, 16.5000, "Current", 90),
    "MAGIC": (28.7624, -17.8922, "Current", 30),
    "VERITAS": (31.6750, -110.9525, "Current", 130),
    "FACT": (28.7624, -17.8922, "Current", 70),
    "CTA-South": (-24.6270, -70.4040, "Future", 90),
    "CTA-North": (28.7624, -17.8922, "Future", 120),
    "SWGO": (-23.0, -67.75, "Future", 315),
    "HAWC": (18.9956, -97.3086, "Current", 0),
    "Whipple": (31.6750, -110.9525, "Past", 90),
    "Durham Mark VI": (-30.317, 149.553, "Past", 330),
    "CANGAROO": (-31.059, 136.805, "Past", 180),
    "CAT": (42.500, 1.500, "Past", 0),
    "HEGRA": (28.7624, -17.8922, "Past", 90),
    "MACE": (32.7797, 78.9644, "Current", 270),
    "TACTIC": (24.5925, 72.7156, "Current", 180),
    "ASTRI Mini-Array": (28.300, -16.510, "Future", 240),
}


# ---------------------------
# GEOMETRY & LABEL HELPERS
# ---------------------------

def radial_offsets(n: int, r: float) -> List[Tuple[float, float]]:
    """Return n evenly spaced (dx, dy) offsets on a circle of radius r (in degrees)."""
    if n == 1:
        return [(0.0, 0.0)]
    ang = np.linspace(0.0, 2.0 * np.pi, n, endpoint=False)
    return [(r * np.cos(a), r * np.sin(a)) for a in ang]


def keep_labels_inside(ax: plt.Axes, texts: List[plt.Text], pad_pts: int) -> None:
    """Shift text objects so their bounding boxes stay inside the axes frame.

    Notes
    -----
    - Operates in display (pixel) coords and converts back to data coords.
    - Apply multiple passes if you change positions elsewhere afterwards.
    """
    renderer = ax.figure.canvas.get_renderer()
    inv = ax.transData.inverted()

    for txt in texts:
        bb = txt.get_window_extent(renderer=renderer)
        ax_bb = ax.get_window_extent()
        move_x, move_y = 0.0, 0.0

        # Compute pixel shifts needed to stay within the frame + padding
        if bb.x0 < ax_bb.x0 + pad_pts:
            move_x += (ax_bb.x0 + pad_pts) - bb.x0
        if bb.x1 > ax_bb.x1 - pad_pts:
            move_x -= bb.x1 - (ax_bb.x1 - pad_pts)
        if bb.y0 < ax_bb.y0 + pad_pts:
            move_y += (ax_bb.y0 + pad_pts) - bb.y0
        if bb.y1 > ax_bb.y1 - pad_pts:
            move_y -= bb.y1 - (ax_bb.y1 - pad_pts)

        if move_x or move_y:
            # Convert pixel shift back to a data shift at the text's position
            dx, dy = inv.transform((bb.x0 + move_x, bb.y0 + move_y)) - inv.transform(
                (bb.x0, bb.y0)
            )
            x, y = txt.get_position()
            txt.set_position((x + dx, y + dy))


def enforce_min_distance_px(
    ax: plt.Axes,
    texts: List[plt.Text],
    points_xy: Dict[str, Tuple[float, float, str]],
    min_px: int,
) -> None:
    """Enforce a *pixel* minimum distance from marker to label center.

    Parameters
    ----------
    ax:
        Target axes (for coordinate transforms).
    texts:
        List of label `Text` objects to adjust.
    points_xy:
        Mapping name -> (x_lon, y_lat, status).
    min_px:
        Minimum distance (pixels) between marker and label center.
    """
    to_disp = ax.transData.transform
    to_data = ax.transData.inverted().transform
    renderer = ax.figure.canvas.get_renderer()

    for txt in texts:
        name = txt.get_text()
        x_pt, y_pt, _ = points_xy[name]

        # Marker in pixel coords
        px_pt = np.array(to_disp((x_pt, y_pt)))

        # Label center in pixel coords (from its bbox)
        bb = txt.get_window_extent(renderer=renderer)
        px_lbl = np.array([bb.x0 + bb.width / 2.0, bb.y0 + bb.height / 2.0])

        v = px_lbl - px_pt
        d = float(np.linalg.norm(v))
        if d < 1e-6:
            v = np.array([1.0, 0.0])
            d = 1.0

        if d < min_px:
            # Push the label center away along the marker->label direction
            shift = (min_px - d) * (v / d)
            x, y = txt.get_position()
            x0, y0 = to_disp((x, y))
            x1, y1 = x0 + shift[0], y0 + shift[1]
            x_new, y_new = to_data((x1, y1))
            txt.set_position((x_new, y_new))


# ---------------------------
# MAIN
# ---------------------------

def main() -> None:
    """Create the map and draw labels with collision handling."""
    proj = ccrs.PlateCarree()
    fig, ax = plt.subplots(figsize=(20, 10), subplot_kw={"projection": proj})

    # Base map
    ax.set_global()
    ax.add_feature(cfeature.OCEAN, color="lightblue", zorder=0)
    ax.add_feature(cfeature.LAND, color="lightgray", zorder=1)
    ax.add_feature(cfeature.BORDERS, linestyle=":", linewidth=0.6, zorder=2)
    ax.gridlines(draw_labels=True, dms=True, x_inline=False, y_inline=False)

    # Group telescopes by exact (lat, lon) to handle coincident sites deterministically
    groups: Dict[Tuple[float, float], List[Tuple[str, str, float]]] = defaultdict(list)
    for name, (lat, lon, status, angle) in TELESCOPES.items():
        groups[(lat, lon)].append((name, status, angle))

    # Draw markers + prepare initial labels
    points_xy: Dict[str, Tuple[float, float, str]] = {}
    texts: List[plt.Text] = []

    for (lat, lon), items in groups.items():
        # Small radial spread (degrees) for coincident sites
        for (name, status, angle), (dx, dy) in zip(
            items, radial_offsets(len(items), r=COINCIDENT_SPREAD_DEG)
        ):
            x = lon + dx
            y = lat + dy

            # Marker
            ax.scatter(
                x,
                y,
                color=STATUS_COLORS[status],
                edgecolors="white",
                s=100,
                alpha=0.95,
                transform=proj,
                zorder=5,
            )
            points_xy[name] = (x, y, status)

            # Initial label position guided by per-site angle (0°=North, 90°=East, etc.)
            phi = np.deg2rad(angle +90)
            tx = x + INITIAL_LABEL_RADIUS_DEG * np.cos(phi)
            ty = y + INITIAL_LABEL_RADIUS_DEG * np.sin(phi)

            # Plain text first (no arrow) → optimize → add arrow later
            t = ax.text(
                tx,
                ty,
                name,
                transform=proj,
                fontsize=11,
                fontweight="bold",
                color="white",
                ha="center",
                va="center",
                bbox=dict(
                    boxstyle="round,pad=0.3",
                    facecolor=STATUS_COLORS[status],
                    edgecolor="none",
                    alpha=0.95,
                ),
                zorder=6,
            )
            texts.append(t)


    # # 2) Enforce pixel-based minimum distance marker <-> label
    # enforce_min_distance_px(ax, texts, points_xy, min_px=MIN_MARKER_LABEL_DIST_PX)

    # 3) Keep labels inside the map frame (a few passes is robust)
    for _ in range(3):
        keep_labels_inside(ax, texts, pad_pts=FRAME_PADDING_PX)

    # 4) Replace texts by single annotate() each, with one leader arrow
    for t in texts:
        name = t.get_text()
        x_pt, y_pt, status = points_xy[name]
        x_txt, y_txt = t.get_position()
        t.remove()

        ax.annotate(
            name,
            xy=(x_pt, y_pt),
            xycoords=proj,
            xytext=(x_txt, y_txt),
            textcoords=proj,
            fontsize=11,
            fontweight="bold",
            color="white",
            bbox=dict(
                boxstyle="round,pad=0.3",
                facecolor=STATUS_COLORS[status],
                edgecolor="white",
                alpha=0.95,
            ),
            arrowprops=dict(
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

    # Legend (de-duplicated, stable order)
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
    ax.legend(legend_handles, ["Current", "Future", "Past"], title="Status",
              loc="lower left", fontsize=12)

    ax.set_title("Locations of Ground-Based Gamma-Ray Telescopes", fontsize=20, pad=20)
    plt.savefig("gamma_ray_telescopes_map.png", dpi=300, bbox_inches="tight")
    plt.savefig("gamma_ray_telescopes_map.pdf",bbox_inches="tight")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()