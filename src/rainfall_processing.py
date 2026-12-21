# Importing the libraries
import os
import numpy as np
import glob
import pandas as pd
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from pathlib import Path
from io_utilis import load_raster

def rainfall_processing(rainfall_dir):
    # First we scan the rainfall folder for all .tif files 
    tif_files = sorted(glob.glob(os.path.join(rainfall_dir, "*.tif")))
    if not tif_files:
        raise FileNotFoundError ("The provided path does not contain any .tif files")   #File not found error if no tifs have been collected from the folder direction
    
    records = []                                                               #Stores all the final outcomes (average rain, max, min)
    for filepath in tif_files:
        # Save the date of each file that is in the name of it file: Year-Month-day
        filename = os.path.basename(filepath)                                  
        date_str = filename.split("_")[0]                                      #We know the firs column is the date before the underscore, so we slit the string before the underscore

        rain_grid= load_raster(filepath)                                       #Runs the function that loads the .tif files. 
            
        records.append({
            "date": date_str,
            "average_precipitation": round(float(np.nanmean(rain_grid)),2),
            "max_precipitation": round(float(np.nanmax(rain_grid)),2),
            "min_precipitation":round(float(np.nanmin(rain_grid)),2)
        })

    df_precipitation = pd.DataFrame(records)                                    #Save the records in a pandas dataframe to later manage the to plot
    df_precipitation ["date"] = pd.to_datetime(df_precipitation["date"], format = "mixed", dayfirst = True)
    return df_precipitation 

#Plots the average precipitation over time

def plot_av_rainfall(x, y, color = "tab:blue", marker = True, title = "Daily averaged precipitation", print_values = False): 
    fig, ax = plt.subplots(figsize=(7,4))
    if marker == True:
        ax.plot(x, y, marker = "o", linestyle = "-", color = color, linewidth = 1.5, markersize = 5, label="Averaged Precipitation")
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

def calculate_rainfall_statistics(rainfall_df, x_days, start_date, period="prior"):
    """Calculate rainfall statistics for a period around a start date.

    Args:
        rainfall_df (pandas.DataFrame): Rainfall data containing ``date`` and
            ``average_precipitation`` columns.
        x_days (int): Number of days to include in the selected period.
        start_date (str or datetime-like): Date from which the period is
            calculated.
        period (str): ``"prior"`` to include the start date and the preceding
            days, or ``"post"`` to include the days after the start date.

    Returns:
        dict: The selected period's start and end dates, average, median,
        maximum, and sum of average precipitation.

    Raises:
        ValueError: If ``x_days`` is not a positive integer, ``period`` is
            invalid, or the expected number of rainfall days is unavailable.
    """
    # validate the x_days is integer and greater than 0
    if not isinstance(x_days, int) or isinstance(x_days, bool) or x_days < 1:
        raise ValueError("x_days must be a positive integer.")


    # validate the period is either 'prior' or 'post'
    period = period.lower()
    if period not in ("prior", "post"):
        raise ValueError("period must be 'prior' or 'post'.")

    # copy the rainfall dataframe to avoid modifying the original data
    data = rainfall_df.copy()
    # convert the date column to datetime format
    data["date"] = pd.to_datetime(data["date"])
    # convert the start date to datetime format
    start_date = pd.to_datetime(start_date)
    
    # The starting date is the end of the prior period and is included.
    if period == "prior":    
        end_date = start_date
        start_date = end_date - pd.Timedelta(days=x_days - 1)
        print(f"start_date: {start_date}, end_date: {end_date}")
    # if the period is post don't include the selected date, the starting date becomes the next date
    elif period == "post":
        start_date = start_date + pd.Timedelta(days=1)
        end_date = start_date + pd.Timedelta(days=x_days - 1)
        print(f"start_date: {start_date}, end_date: {end_date}")
    else:
        raise ValueError("period must be either 'prior' or 'post'")

    # Select the rows in the specified date range
    selected = data[(data["date"] >= start_date) & (data["date"] <= end_date)]
    # Drop any rows with missing values in the average_precipitation column
    values = selected["average_precipitation"].dropna()

    # validate that the number of selected values matches the expected number of days
    if len(values) != x_days:
        raise ValueError(
            f"Could not find {x_days} rainfall days from "
            f"{start_date.date()} to {end_date.date()}."
        )
    
    # print(f"Selected values: {selected}")
    # print(f"Selected values: {values}")
    # print(f"Number of selected values: {len(values)}")

    # return the statistics as a dictionary
    return {"start_date": start_date.date().isoformat(),
            "end_date": end_date.date().isoformat(),
            "average": round(float(values.mean()), 2),
            "median": round(float(values.median()), 2),
            "max": round(float(values.max()), 2),
            "sum": round(float(values.sum()), 2)}


# def main(rainfall_dir):
#    x_days = int(input("Enter the number of days for rainfall statistics (X): "))
#    start_date = input("Enter the start date (YYYY-MM-DD): ")
#    period = input("Enter the period ('prior' or 'post'): ")

#    return calculate_rainfall_statistics(
#        rainfall_processing(rainfall_dir), x_days, start_date, period
#    )

# hazard_map = load_raster(r"data\Natural_hazard_image\NH_EVENT_DETECTION.tif")
# rainfall_dir = r"data\Rainfall_images"

# rainfall_statistics = main(hazard_map, rainfall_dir)
# print("Rainfall statistics calculated successfully.")
# print(f"Start date: {rainfall_statistics['start_date']}")
# print(f"End date: {rainfall_statistics['end_date']}")
# print(f"Average: {rainfall_statistics['average']}")
# print(f"Median: {rainfall_statistics['median']}")
# print(f"Maximum: {rainfall_statistics['max']}")
# print(f"Sum: {rainfall_statistics['sum']}")

def export_event_statistics_to_csv(rainfall_df, event_date="2020-04-17", output_path="outputs/event_rainfall_statistics.csv"):
    """Export rainfall statistics around an event date to a CSV file.

    Calculates statistics for one-, two-, and three-day prior and post-event
    periods, then writes the results to ``output_path``.

    Args:
        rainfall_df (pandas.DataFrame): Rainfall data containing ``date`` and
            ``average_precipitation`` columns.
        event_date (str or datetime-like): Date used as the event reference.
        output_path (str or pathlib.Path): Destination CSV file path.

    Returns:
        pathlib.Path: The path of the written CSV file.

    Raises:
        ValueError: If a requested rainfall period does not contain the
            expected number of days.
    """

    # a list to hold the rows of the CSV file
    rows = []

    # a list to hold the period and days combinations to loop through all of them
    combinations = [
    ("prior", 1),
    ("prior", 2),
    ("prior", 3),
    ("post", 1),
    ("post", 2),
    ("post", 3)
]

    for period, x_days in combinations:

        stats = calculate_rainfall_statistics(
            rainfall_df, x_days, event_date, period
        )

        rows.append({
            "event_date": event_date,
            "period": period,
            "days": x_days,
            "start_date": stats["start_date"],
            "end_date": stats["end_date"],
            "average": stats["average"],
            "median": stats["median"],
            "max": stats["max"],
            "sum": stats["sum"]
        })
            
    # convert the rows list to a DataFrame and save it as a CSV file on outputs folder
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output_path, index=False)
    return output_path
    
    
    
    # print(f"first row: {rows[0]}")
    # print(f"second row: {rows[1]}")
    # print(f"third row: {rows[2]}")