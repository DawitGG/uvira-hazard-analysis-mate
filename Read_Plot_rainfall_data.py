# Importing the libraries
import os
import numpy as np
import rasterio 
import glob
import pandas as pd
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

#Create all the functions: 
    #This functions analyses the precipitaitons map and returns the rainfall maps without the NoData with NaN values, also gives some stadistics from the data.
def read_rainfall_rasterio(filepath):
    with rasterio.open(filepath) as src:
            if not src.dtypes[0].startswith("float"):
                print(f"Values from the file are not FLoat, data type is {src.dtypes[0]}")
                rainfall_data = src.read(1).astype(float)               # Read the rainfall values from the TIFF file as float
            else: 
                rainfall_data = src.read(1)                             # Read the rainfall values from the TIFF 

            nodata_val = src.nodata                                     #Saves the value of the no data value 

            if nodata_val is not None:
                  rainfall_data [rainfall_data == nodata_val] = np.nan  # Replace the not data value with a Not a number (Nan) value 

            #We perform some statistics to understand the data 

            total_pixels = rainfall_data.size
            nodata_count = int(np.isnan(rainfall_data).sum())           #np.isnan()return a bolean array indicating where the values are NaN, and then we sum the boolean array to get the count of NaN values
            valid_pixels = total_pixels-nodata_count                    #How many pixels have actual Precip. information 
            nodata_pct = round((nodata_count/total_pixels)*100, 3)      #Percentage of pixels with no data value

            stats = {
                  "file" : os.path.basename(filepath),                #Saves a library with stadistics information about the precipitation data 
                  "number_of_bands": src.count,
                  "shape": rainfall_data.shape,
                  "NoData_tag": nodata_val,
                  "total_pixels": total_pixels, 
                  "pixels_with_numbers": valid_pixels,
                  "pixels_with_nodata": nodata_count,
                  "nodata_percentage": nodata_pct,                    #returns the mporcentage of NoDta values in the file 
                  "min_rain": round(np.nanmin(rainfall_data), 2),     #returns the minimum value of the array, ignoring NaN values
                  "max_rain": round(np.nanmax(rainfall_data), 2),     #returns the maximum value of the array, ignoring NaN values
                  "Coordinate_system (CRS)": src.crs,                 #Coordinate system (CRS) of the raster
                  "Pixel_size": src.res                               #Size of the pixels in the file
            }
            
    return rainfall_data, stats

    #This functions analyses the hazard map and returns the hazard map without the NoData with NaN vlaues
def read_hazmap_rasterio(filepath):
    clean_path = filepath.strip().strip('"').strip("'")
    with rasterio.open(clean_path) as src:
            if not src.dtypes[0].startswith("float"):
                print(f"Values from the file are not FLoat, data type is {src.dtypes[0]}")
                hazard_map = src.read(1).astype(float)               # Read the hazard pixels from the TIFF file as float
            else: 
                hazard_map = src.read(1)                             # Read the hazard pixels from the TIFF 

            nodata_val = src.nodata                                  #Saves the value of the no data value 

            if nodata_val is not None:
                  hazard_map [hazard_map == nodata_val] = np.nan     # Replace the not data value with a Not a number (Nan) value 

            #We perform some statistics to understand the data 

            total_pixels = hazard_map.size
            nodata_count = int(np.isnan(hazard_map).sum())              #np.isnan()return a bolean array indicating where the values are NaN, and then we sum the boolean array to get the count of NaN values
            valid_pixels = total_pixels-nodata_count                    #How many pixels have actual hazard information 
            nodata_pct = round((nodata_count/total_pixels)*100, 3)      #Percentage of pixels with no data value

            stats = {
                  "file" : os.path.basename(filepath),                #Saves a library with stadistics information about the hazard data 
                  "number_of_bands": src.count,
                  "shape": hazard_map.shape,
                  "NoData_tag": nodata_val,
                  "total_pixels": total_pixels, 
                  "pixels_with_numbers": valid_pixels,
                  "pixels_with_nodata": nodata_count,
                  "nodata_percentage": nodata_pct,                    #returns the mporcentage of NoDta values in the file 
                  "min_hazard": round(np.nanmin(hazard_map), 2),        #returns the minimum value of the array, ignoring NaN values
                  "max_hazard": round(np.nanmax(hazard_map), 2),        #returns the maximum value of the array, ignoring NaN values
                  "Coordinate_system (CRS)": src.crs,                 #Coordinate system (CRS) of the raster
                  "Pixel_size": src.res                               #Size of the pixels in the file
            }
    print("\n",f"Processed Natural Hazard map from the file {stats['file']}\nthe stadistics fromt the file {stats}")
    return hazard_map

    #This function, based on a HAZARD MAP (liek teh one obtained with the as function) and a FOLDER FILE containing all the data from precipitaion (well organized data, with proper names),
    # reads all the .tif files, analyzes them and with the function read_rainfall_rasterio, extracts the precipitaiton for each of them, also gives some stadistics. 
    # Finally compares it with the cells with data values of the NH map, and returns a table with the dates, average precipitation, maximun and minimun. Note: Does not take into account cells from the NH map with NaN values. 

def rainfall_processing(hazmap, rain_folder):
    #First we scan the rainfall folder for all .tif files 
    tif_files = sorted(glob.glob(os.path.join(rain_folder, "*.tif")))
    #rainfall_grids = {} #Stores all the masked 2D rainfall array for each date             #Ask the professor or TA if it is recomendable to save al rains, if it is not we can just delete this line
    records = [] #Stores all teh summary of stadistics (average rain, max, min)
    for filepath in tif_files:
        #First, I want to save the date of each file that is in the name of it file: Year-Month-day
        filename = os.path.basename(filepath)
        date_str = filename.split("_")[0] #We know the firs column is the date before the underscore, so we slit the string before the underscore
        year, month, day = date_str.split("-") #We split again the date from before to have the exact year, month and date. Not exactly necessary

        # We run the function for reading the raindata
        rain_grid, stats = read_rainfall_rasterio(filepath)

        print("\n", f"Processed rainfall data for {date_str} {stats}")

        masked_rain =np.where(np.isnan(hazmap), np.nan, rain_grid)  #Mask the rainfall data with the hazard data, if there is a hazard, we keep the rainfall value, if not we set it to NaN

        #Save the rainfall grid for each date in a dictionary. Again not necessary, but useful for later information required
        #rainfall_grids[date_str] = masked_rain                                         #Ask the professor or TA if it is recomendable to save al rains, if it is not we can just delete this line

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

# Here starts the code

# input data: 

rainfall_folder_path = r"uvira-hazard-analysis-mate\data\Rainfall_images"


hazard_map_path = r"uvira-hazard-analysis-mate\data\Natural_hazard_image\NH_EVENT_DETECTION.tif"


# out put 

    # this output is an array from the NH map
hazard_map = read_hazmap_rasterio(hazard_map_path)
    
    # this output is a pandas data frame with the date, average precipitation, max adn minimun  
df_rainfall_mm = rainfall_processing(hazard_map, rainfall_folder_path)

    # Here plots the average rainfall in the area, over time.


def plot_av_rainfall(x, y, color = "tab:blue", marker = True, title = "Averaged daily precipitation"):
    fig, ax = plt.subplots(figsize=(7,4))
    if marker == True:
        ax.plot(x, y, marker = "o", linestyle = "-", color = color, linewidth = 1.5, markersize = 5, label="Average Precipitation")
    else: 
        ax.plot(x, y, linestyle = "-", color = color, linewidth = 1.5, label="Average Precipitation")
    ax.set_title(title)
    for i, j in zip(x, y):
        ax.text(i, j+0.1, str(j), fontsize=9,ha='left')
    ax.set_ylabel("Precipitation (mm)")
    ax.set_xlabel("Time (days)")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.autofmt_xdate()
    
    plt.tight_layout()
    plt.show()
    return
plot_av_rainfall(df_rainfall_mm["date"], df_rainfall_mm["average_precipitation"], "r", True, "Daily average precipitation")


"""
fig, ax = plt.subplots(figsize=(7,4))
ax.plot(df_rainfall_mm["date"], df_rainfall_mm["average_precipitation"], marker="o", linestyle="-", color="tab:blue", linewidth=1.5, markersize=5, label="Mean_Precipitation")
ax.set_title("AVERAGED DAILY PRECIPITATION")
for i, j in zip(df_rainfall_mm["date"], df_rainfall_mm["average_precipitation"]):
     ax.text(i, j+0.1, str(j), fontsize=9,ha='left')
ax.set_ylabel("Precipitation (mm)")
ax.set_xlabel("Time (days)")
ax.grid(True, linestyle="--", alpha=0.5)
fig.autofmt_xdate()
plt.tight_layout()
plt.show()
"""