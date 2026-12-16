"""Tasks 3 to 5: binary hazard map, landslide / flash flood split, and map export.

Functions
---------
make_binary_map   turn the natural hazard (NH) likelihood map into a 0/1 map (task 3)
count_area        count the pixels with a given value and convert them to km2
classify_hazards  split the affected pixels into landslide and flash flood (task 4)
plot_binary_map   draw a 0/1 map and save it as an image, 600 dpi by default (task 5)

All 0/1 maps are float32 arrays: 1 = yes, 0 = no, NaN = no data.
An integer array cannot store NaN, which is why float32 is used.
"""

from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from scipy import ndimage


def make_binary_map(nh_map, threshold=0.5, ask_user=False):
    """Turn the NH likelihood map (0 to 1) into a 0/1 map.

    Pixels with likelihood >= threshold become 1 (affected), the others 0.
    NaN pixels (no data) stay NaN.

    Parameters
    ----------
    nh_map : 2D array with values from 0 to 1 and NaN for no data
    threshold : float between 0 and 1
    ask_user : if True, the threshold is typed in by the user when the code runs
    """
    if ask_user:
        threshold = float(input("Threshold (0-1): "))

    if not 0 <= threshold <= 1:
        raise ValueError(f"Threshold must be between 0 and 1, not {threshold}")

    # np.where(condition, value if True, value if False)
    binary_map = np.where(nh_map >= threshold, 1, 0).astype(np.float32)
    # put the no data pixels of the original map back as NaN
    binary_map[np.isnan(nh_map)] = np.nan
    return binary_map


def count_area(array, value=1, pixel_size_m=30):
    """Return (number of pixels, area in km2) of the pixels equal to `value`.

    NaN pixels are never counted. pixel_size_m is the side of one square pixel in metres.
    """
    n_pixels = int(np.sum(array == value))
    area_km2 = n_pixels * pixel_size_m**2 / 1e6  # m2 -> km2
    return n_pixels, area_km2


def classify_hazards(binary_map, slope_map, stream_map,
                     min_stream_order=4, max_flood_slope=20, flat_slope=3,
                     buffer_pixels=1):
    """Split the affected pixels of a 0/1 map into landslide and flash flood.

    A pixel is "flood terrain" if
      - it is near a big stream (order >= min_stream_order) and slope <= max_flood_slope, or
      - it is very flat (slope <= flat_slope). Use flat_slope=None to switch this rule off.
    "Near" means the big streams are widened by buffer_pixels on each side (0 = no widening).

    Affected pixels on flood terrain are flash flood, all other affected pixels are landslide.
    Each affected pixel ends up in exactly one of the two maps.

    Returns
    -------
    landslide_map, flash_flood_map : float32 arrays with 1, 0 and NaN (no data)
    """
    if not (binary_map.shape == slope_map.shape == stream_map.shape):
        raise ValueError("binary_map, slope_map and stream_map must have the same shape, got "
                         f"{binary_map.shape}, {slope_map.shape} and {stream_map.shape}")
    if buffer_pixels < 0:
        raise ValueError(f"buffer_pixels must be 0 or more, not {buffer_pixels}")

    affected = binary_map == 1  # NaN == 1 is False, so no data is never affected

    # big streams, widened by buffer_pixels on each side
    near_big_stream = stream_map >= min_stream_order
    if buffer_pixels > 0:
        near_big_stream = ndimage.binary_dilation(near_big_stream, iterations=buffer_pixels)

    flood_terrain = near_big_stream & (slope_map <= max_flood_slope)
    if flat_slope is not None:
        flood_terrain = flood_terrain | (slope_map <= flat_slope)

    # & = and, ~ = not
    flash_flood_map = (affected & flood_terrain).astype(np.float32)
    landslide_map = (affected & ~flood_terrain).astype(np.float32)

    no_data = np.isnan(binary_map)
    flash_flood_map[no_data] = np.nan
    landslide_map[no_data] = np.nan

    return landslide_map, flash_flood_map


def plot_binary_map(binary_map, title, output_path, color="black",
                    labels=("Not affected", "Affected"), nodata_color="lightgrey", dpi=600):
    """Draw a 0/1 map with a legend and save it as an image.

    0 is drawn white, 1 in `color` and NaN (no data) in `nodata_color`.
    Missing folders in output_path are created. Returns the path of the saved image.
    """
    cmap = ListedColormap(["white", color])
    cmap.set_bad(nodata_color)  # colour used for NaN pixels

    fig, ax = plt.subplots(figsize=(7, 6))
    ax.imshow(binary_map, cmap=cmap, vmin=0, vmax=1, interpolation="nearest")

    # a legend is clearer than a colour bar when there are only two classes
    legend_items = [Patch(facecolor="white", edgecolor="grey", label=labels[0]),
                    Patch(facecolor=color, edgecolor="grey", label=labels[1]),
                    Patch(facecolor=nodata_color, edgecolor="grey", label="No data")]
    ax.legend(handles=legend_items, loc="upper left", bbox_to_anchor=(1.02, 1), frameon=False)

    ax.set_title(title)
    ax.set_xlabel("Column (pixel)")
    ax.set_ylabel("Row (pixel)")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=dpi, bbox_inches="tight")  # "tight" keeps the legend in the image
    plt.show()
    return output_path
