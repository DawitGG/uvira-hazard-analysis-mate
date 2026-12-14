"""Helpers for locating and reading raster (GeoTIFF) files."""

from pathlib import Path

import numpy as np
import rasterio


def find_tif(folder, keyword=None):
    """Return the path of the single .tif file in `folder`.
    
        Parameters
        ----------
        folder : str or Path
            Folder to search (not recursive).
        keyword : str, optional
            If given, only file names containing this text (case-insensitive)
            are considered.
    
        Raises
        ------
        FileNotFoundError
            If the folder does not exist or no file matches.
        ValueError
            If more than one file matches.
    """
    folder = Path(folder)
    if not folder.is_dir():
        raise FileNotFoundError(f"Folder not found: {folder}")

    candidates = sorted(folder.glob("*.tif"))
    if keyword:
        candidates = [p for p in candidates if keyword.lower() in p.name.lower()]

    if not candidates:
        raise FileNotFoundError(f"No matching .tif file in {folder}")
    if len(candidates) > 1:
        raise ValueError(f"Several files match: {[p.name for p in candidates]}")
    return candidates[0]


def load_raster(path, nodata_to_nan=False):
    """Read band 1 of a raster as a numpy array.
    
        Parameters
        ----------
        path : str or Path
            Path to the raster file.
        nodata_to_nan : bool, default False
            If True and the file declares a nodata value, those pixels become NaN
            (the array is converted to float32). Leave False to keep the original
            dtype, for example integer stream-order values.
    
        Returns
        -------
        array : np.ndarray
            2D array of pixel values.
        profile : dict
            Raster metadata (nodata value, dtype, CRS, transform, ...).
    """
    with rasterio.open(path) as src:
        array = src.read(1)
        profile = src.profile

    nodata = profile.get("nodata")
    if nodata_to_nan and nodata is not None:
        array = array.astype("float32")
        array[array == nodata] = np.nan

    return array, profile