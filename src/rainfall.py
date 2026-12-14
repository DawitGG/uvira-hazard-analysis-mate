import pandas as pd
from pathlib import Path
from Read_Plot_rainfall_data import load_rainfall_data

def calculate_rainfall_statistics(rainfall_df, x_days, start_date, period="prior"):
    # copy the rainfall dataframe to avoid modifying the original data
    data = rainfall_df.copy()
    # convert the date column to datetime format
    data["date"] = pd.to_datetime(data["date"])
    # convert the start date to datetime format
    start_date = pd.to_datetime(start_date)

    if period == "prior":
        # The starting date is the end of the prior period and is included.
        end_date = start_date
        start_date = end_date - pd.Timedelta(days=x_days - 1)
        print(f"start_date: {start_date}, end_date: {end_date}")
    elif period == "post":
        end_date = start_date + pd.Timedelta(days=x_days - 1)
        print(f"start_date: {start_date}, end_date: {end_date}")
    else:
        raise ValueError("period must be either 'prior' or 'post'")

x_days = int(input("Enter the number of days for rainfall statistics (X): "))
start_date = input("Enter the start date (YYYY-MM-DD): ")
period = input("Enter the period ('prior' or 'post'): ")

calculate_rainfall_statistics(load_rainfall_data(), x_days, start_date, period)

def export_event_statistics_to_csv():
    print("Exporting event statistics to CSV...")