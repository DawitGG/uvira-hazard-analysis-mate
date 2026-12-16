# Importing the libraries
import os
import numpy as np
import glob
import pandas as pd
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from io_utilis import load_raster

def rainfall_processing(hazmap, rain_folder):
    #First we scan the rainfall folder for all .tif files 
    tif_files = sorted(glob.glob(os.path.join(rain_folder, "*.tif")))
    records = []                                                                             #Stores all teh summary of stadistics (average rain, max, min)
    for filepath in tif_files:
        #First, I want to save the date of each file that is in the name of it file: Year-Month-day
        
        filename = os.path.basename(filepath)
        date_str = filename.split("_")[0] #We know the firs column is the date before the underscore, so we slit the string before the underscore
        year, month, day = date_str.split("-") #We split again the date from before to have the exact year, month and date. Not exactly necessary

        # We run the function for reading the raindata
        rain_grid= load_raster(filepath)


        masked_rain =np.where(np.isnan(hazmap), np.nan, rain_grid)  #Mask the rainfall data with the hazard data, if there is a hazard, we keep the rainfall value, if not we set it to NaN

        records.append({
            "date": date_str,
            "average_precipitation": round(float(np.nanmean(masked_rain)),2),
            "max_precipitation": round(float(np.nanmax(masked_rain)),2),
            "min_precipitation":round(float(np.nanmin(masked_rain)),2)
        })

    #We save the records in a pandas dataframe to later manage the to plot
    df_precipitation = pd.DataFrame(records)
    df_precipitation ["date"] = pd.to_datetime(df_precipitation["date"])
    return df_precipitation 


def plot_av_rainfall(x, y, color = "tab:blue", marker = True, title = "Averaged daily precipitation", print_values = False):
    fig, ax = plt.subplots(figsize=(7,4))
    if marker == True:
        ax.plot(x, y, marker = "o", linestyle = "-", color = color, linewidth = 1.5, markersize = 5, label="Average Precipitation")
    else: 
        ax.plot(x, y, linestyle = "-", color = color, linewidth = 1.5, label="Average Precipitation")
    ax.set_title(title)
    if print_values == True:
        for i, j in zip(x, y):
            ax.text(i, j+0.1, str(j), fontsize=9,ha='left')
    ax.set_ylabel("Precipitation (mm)")
    ax.set_xlabel("Time (days)")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.autofmt_xdate()
    plt.tight_layout()
    plt.show()
    return

def load_rainfall_data():
    # Read the hazard map and all rainfall maps.
    rainfall_folder_path = r"uvira-hazard-analysis-mate\data\Rainfall_images"
    hazard_map_path = r"uvira-hazard-analysis-mate\data\Natural_hazard_image\NH_EVENT_DETECTION.tif"
    hazard_map = load_raster(hazard_map_path)
    return rainfall_processing(hazard_map, rainfall_folder_path)



