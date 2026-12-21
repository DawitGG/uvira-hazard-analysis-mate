from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from rainfall_processing import (rainfall_processing, calculate_rainfall_statistics, export_event_statistics_to_csv,)

class HazardAnalysisGUI:
    """Tkinter window to run the hazard and rainfall workflow."""

    def __init__(self, root):
        self.root = root
        self.root.title("Uvira Natural Hazard Analysis")
        self.root.resizable(False, False)

        # Default folders relative to the project root
        self.data_dir = tk.StringVar(value=str(PROJECT_ROOT / "data"))
        self.output_dir = tk.StringVar(value=str(PROJECT_ROOT / "outputs"))

         # Rainfall parameters (Tasks 6-9)
        self.event_date = tk.StringVar(value="2020-04-17")
        self.x_days = tk.StringVar(value="3")
        self.period = tk.StringVar(value="prior")

        self._build_layout()

    def _build_layout(self):
        pad = {"padx": 6, "pady": 4}

        # --- 3. Rainfall Analysis (Tasks 6-9) ---
        rain = tk.LabelFrame(self.root, text="3. Rainfall Analysis (Tasks 6-9)", padx=8, pady=6)
        rain.pack(fill="x", padx=10, pady=6)

        tk.Label(rain, text="Date (YYYY-MM-DD):").grid(row=0, column=0, sticky="w", **pad)
        tk.Entry(rain, textvariable=self.event_date, width=14).grid(row=0, column=1, sticky="w", **pad)

        tk.Label(rain, text="Days (X):").grid(row=1, column=0, sticky="w", **pad)
        tk.Entry(rain, textvariable=self.x_days, width=14).grid(row=1, column=1, sticky="w", **pad)

        tk.Label(rain, text="Period:").grid(row=2, column=0, sticky="w", **pad)
        period_frame = tk.Frame(rain)
        period_frame.grid(row=2, column=1, sticky="w", **pad)
        tk.Radiobutton(period_frame, text="prior (incl. date)", variable=self.period, value="prior").pack(side="left")
        tk.Radiobutton(period_frame, text="post", variable=self.period, value="post").pack(side="left")

        btn_frame_r = tk.Frame(rain)
        btn_frame_r.grid(row=0, column=2, rowspan=3, padx=16, sticky="ns")

        tk.Button(btn_frame_r, text="Plot Daily Rainfall", width=22, command=self.run_plot_rainfall).pack(pady=3)
        tk.Button(btn_frame_r, text="Calculate Statistics", width=22, command=self.run_rainfall_stats).pack(pady=3)
        tk.Button(btn_frame_r, text="Export Event CSV (X=1,2,3)", width=22, command=self.run_export_csv).pack(pady=3)

        status_frame = tk.LabelFrame(self.root, text="Status & Results", padx=8, pady=6)
        status_frame.pack(fill="both", expand=True, padx=10, pady=(6, 10))

        self.log_box = tk.Text(status_frame, height=11, width=68, state="disabled", wrap="word")
        scrollbar = tk.Scrollbar(status_frame, command=self.log_box.yview)
        self.log_box.configure(yscrollcommand=scrollbar.set)
        self.log_box.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.log("Ready. Choose your folders and click any button to run.")

    def log(self, message):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")
        self.root.update_idletasks()

    def _load_rainfall_df(self):
            rain_dir = Path(self.data_dir.get()) / "Rainfall_images"
            return rainfall_processing(str(rain_dir))

    def run_rainfall_stats(self):
        df = self._load_rainfall_df()
        x_days = int(self.x_days.get())
        date = self.event_date.get().strip()
        period = self.period.get()

        stats = calculate_rainfall_statistics(df, x_days, date, period)
        self.log(
            f"Rainfall stats ({period}, X={x_days} days, {stats['start_date']} to {stats['end_date']}):\n"
            f"  Average: {stats['average']} mm\n"
            f"  Median:  {stats['median']} mm\n"
            f"  Max:     {stats['max']} mm\n"
            f"  Sum:     {stats['sum']} mm"
        )

    def run_export_csv(self):
        df = self._load_rainfall_df()
        date = self.event_date.get().strip()
        out_path = Path(self.output_dir.get()) / "event_rainfall_statistics.csv"
        saved = export_event_statistics_to_csv(df, event_date=date, output_path=str(out_path))
        self.log(f"Exported X=1,2,3 prior & post statistics to:\n  {saved}")
        


if __name__ == "__main__":
    root = tk.Tk()
    HazardAnalysisGUI(root)
    root.mainloop()