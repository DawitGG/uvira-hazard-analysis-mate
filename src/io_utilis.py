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


def load_raster(path, statistics = False):
    """Read band 1 of a raster as a numpy array.
    
         If nodata_to_nan is True and the file declares a nodata value, those
    pixels become NaN (the array is converted to float32).
    """
    with rasterio.open(path) as src:
        array = src.read(1).astype("float32")  
        nodata = src.nodata
        
        if nodata is not None:
            array[array == nodata] = np.nan

        total_pixels = array.size
        nodata_count = int(np.isnan(array).sum())
        nodata_pct = round((nodata_count/total_pixels)*100, 3) 
        
        if nodata_pct >=30:
            print(f"Warning: {Path(path).name} has {nodata_pct}% of pixels with NoData.")
            
        if statistics == True:
            stats = {
                            "number_of_bands": src.count,
                            "shape": array.shape,
                            "total_pixels": total_pixels, 
                            "pixels_with_nodata": nodata_count,
                            "nodata_percentage": nodata_pct,                    #returns the mporcentage of NoDta values in the file 
                            "min_value": round(np.nanmin(array), 2),     #returns the minimum value of the array, ignoring NaN values
                            "max_value": round(np.nanmax(array), 2),     #returns the maximum value of the array, ignoring NaN values
                            "Coordinate_system (CRS)": src.crs,                 #Coordinate system (CRS) of the raster
                            "Pixel_size": src.res                               #Size of the pixels in the file
                        }
            print("\n", f"{Path(path).name} Processed rainfall statistics: {stats}")

    return array