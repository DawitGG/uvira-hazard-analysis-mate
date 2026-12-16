import pandas as pd
from pathlib import Path
from Read_Plot_rainfall_data import load_rainfall_data

def calculate_rainfall_statistics(rainfall_df, x_days, start_date, period="prior"):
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

x_days = int(input("Enter the number of days for rainfall statistics (X): "))
start_date = input("Enter the start date (YYYY-MM-DD): ")
period = input("Enter the period ('prior' or 'post'): ")

rainfall_stats = calculate_rainfall_statistics(load_rainfall_data(), x_days, start_date, period)
# print(f"Rainfall statistics for {x_days} days {period} {start_date}:")
# print(f"Start date: {rainfall_stats['start_date']}")
# print(f"End date: {rainfall_stats['end_date']}")
# print(f"Average: {rainfall_stats['average']}")
# print(f"Median: {rainfall_stats['median']}")
# print(f"Maximum: {rainfall_stats['max']}")
# print(f"Sum: {rainfall_stats['sum']}")

def export_event_statistics_to_csv(rainfall_df, event_date="2020-04-17", output_path="event_rainfall_statistics.csv"):

    # a list to hold the rows of the CSV file
    rows = []

    for period in ("prior", "post"):
        for x_days in (1, 2, 3):
            stats = calculate_rainfall_statistics(rainfall_df, x_days,event_date, period)

            # append a dictionary with the statistics to the rows list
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
            
    # convert the rows list to a DataFrame and save it as a CSV file
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output_path, index=False)
    return output_path
    
    
    # print(f"first row: {rows[0]}")
    # print(f"second row: {rows[1]}")
    # print(f"third row: {rows[2]}")
    
    

export_event_statistics_to_csv(load_rainfall_data(), event_date="2020-04-17")


if __name__ == "__main__":
    # Run task 9 with the rainfall data from task 7.
    rainfall_df = load_rainfall_data()
    export_event_statistics_to_csv(rainfall_df)