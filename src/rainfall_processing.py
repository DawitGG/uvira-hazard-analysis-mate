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
    records = []                                                               #Stores all the final outcomes (average rain, max, min)
    for filepath in tif_files:
        
        filename = os.path.basename(filepath)                                  #First, I want to save the date of each file that is in the name of it file: Year-Month-day
        date_str = filename.split("_")[0]                                      #We know the firs column is the date before the underscore, so we slit the string before the underscore

        rain_grid= load_raster(filepath)                                       #Runs the function that loads the .tif files. 
       
        if rain_grid.shape != hazmap.shape:
            raise ValueError(f"Shape mismatch in {filename}: NH = {hazmap.shape} vs precip. = {rain_grid.shape} array")
        
        masked_rain =np.where(np.isnan(hazmap), np.nan, rain_grid)             #Compare the hazard Map with the rainfall map. If a NH cell is NaN, then the masked rainfall map will consider that cell also NaN even though it has a value. 

        records.append({
            "date": date_str,
            "average_precipitation": round(float(np.nanmean(masked_rain)),2),
            "max_precipitation": round(float(np.nanmax(masked_rain)),2),
            "min_precipitation":round(float(np.nanmin(masked_rain)),2)
        })

    df_precipitation = pd.DataFrame(records)                                    #We save the records in a pandas dataframe to later manage the to plot
    df_precipitation ["date"] = pd.to_datetime(df_precipitation["date"], format = "mixed", dayfirst = True)
    return df_precipitation 


def plot_av_rainfall(x, y, color = "tab:blue", marker = True, title = "Averaged daily precipitation", print_values = False): #Plots the average precipitation over time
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




