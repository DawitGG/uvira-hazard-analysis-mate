"""Functions for plotting raster maps and exporting them as images."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch



def save_map(array, title, output_path, cmap="viridis", cbar_label="",
             vmin=None, vmax=None, ticks=None, dpi=600, show=True):
    """Plot a 2D array with a colorbar and save it as an image (600 dpi default)."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(array, cmap=cmap, vmin=vmin, vmax=vmax)
    ax.set_title(title)
    ax.set_xlabel("Column (pixel)")
    ax.set_ylabel("Row (pixel)")
    fig.colorbar(im, ax=ax, label=cbar_label, ticks=ticks)

    fig.savefig(output_path, dpi=dpi, bbox_inches="tight")
    if show:
        plt.show()
    plt.close(fig)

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
    