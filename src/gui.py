from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import matplotlib
import matplotlib.pyplot as plt

matplotlib.use("TkAgg")  # open the maps in Tkinter windows, like the rest of the GUI

from hazard_mapping import make_binary_map, count_area, classify_hazards
from io_utilis import find_tif, load_raster
from plotting import save_map, plot_binary_map
from rainfall_processing import (rainfall_processing, plot_av_rainfall, calculate_rainfall_statistics, export_event_statistics_to_csv,)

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

        # Hazard mapping settings (Tasks 3-5), same defaults as in the notebook
        self.nh_threshold = tk.StringVar(value="0.5")
        self.min_stream_order = tk.StringVar(value="4")
        self.max_flood_slope = tk.StringVar(value="20")
        self.flat_slope = tk.StringVar(value="3")
        self.buffer_pixels = tk.StringVar(value="1")

        self._build_layout()

    def _build_layout(self):
        pad = {"padx": 6, "pady": 4}

        # --- 1. Folders ---
        folders = tk.LabelFrame(self.root, text="1. Folders", padx=8, pady=6)
        folders.pack(fill="x", padx=10, pady=6) 

        tk.Label(folders, text="Data folder:").grid(row=0, column=0, sticky="w", **pad)
        tk.Entry(folders, textvariable=self.data_dir , width=48).grid(row=0, column=1, **pad)
        tk.Button(folders, text="Browse...", command=self._browse_data).grid(row=0, column=2, **pad)

        tk.Label(folders,text="Output folder").grid(row=1, column=0, sticky="w", **pad)        
        tk.Entry(folders,textvariable=self.output_dir, width=48).grid(row=1, column=1, **pad)
        tk.Button(folders,text="Browse...", command=self._browse_output).grid(row=1, column= 2, **pad)

        # --- 2. Hazard Mapping (Tasks 3-5) ---
        hazard = tk.LabelFrame(self.root, text="2. Hazard Mapping (Tasks 1-5)", padx=8, pady=6)
        hazard.pack(fill="x", padx=10, pady=6)

        # One row per setting: name, input box, short explanation
        settings = [
            ("Hazard threshold (0-1):", self.nh_threshold, "this likelihood or higher = affected"),
            ("Min stream order (0-8):", self.min_stream_order, "this order or higher = big stream"),
            ("Max flood slope (degrees):", self.max_flood_slope, "steepest flood area near a big stream"),
            ("Flat slope (degrees):", self.flat_slope, "this flat or flatter = always flood (empty = off)"),
            ("Stream buffer (pixels):", self.buffer_pixels, "widens the big streams (1 pixel = 30 m)"),
        ]
        for row, (name, variable, explanation) in enumerate(settings):
            tk.Label(hazard, text=name).grid(row=row, column=0, sticky="w", **pad)
            tk.Entry(hazard, textvariable=variable, width=8).grid(row=row, column=1, **pad)
            tk.Label(hazard, text=explanation, fg="gray35").grid(row=row, column=2, sticky="w", **pad)

        hazard_buttons = tk.Frame(hazard)
        hazard_buttons.grid(row=len(settings), column=0, columnspan=3, pady=(8, 2))
        tk.Button(hazard_buttons, text="Task 1-2: Export Slope and\n Stream network maps (600 dpi) ", width=28,
                  command=self.run_surface_maps).pack(side="left", padx=4)
        tk.Button(hazard_buttons, text="Task 3: \nAffected Area Map", width=20,
                  command=self.run_binary_map).pack(side="left", padx=4)
        tk.Button(hazard_buttons, text="Tasks 4-5: \nLandslide & Flood Maps", width=26,
                  command=self.run_landslide_flood_maps).pack(side="left", padx=4)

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

    # --- Hazard mapping (Tasks 1-2) ---
    def run_surface_maps(self):
        try:
            land_dir = Path(self.data_dir.get()) / "Land_Surface_data" 
            out_dir = Path(self.output_dir.get())

            slope_path = find_tif(land_dir, keyword="slope")
            stream_path = find_tif(land_dir, keyword="stream")

            slope = load_raster(slope_path)
            stream = load_raster(stream_path)

            save_map(slope,"Slope Map", out_dir / "slope.png", cmap="terrain", cbar_label="Slope", show=True) 
            save_map(stream,"Stream Network Map", out_dir / "stream_network.png", cmap="Blues", cbar_label="Stream order", show=True)
            self.log(f"Saved slope.png and stream_network.png (600 dpi) to {out_dir}")

        except Exception as exc:
            self.log(f"Error: {exc}")
            messagebox.showerror("Task 1-2", str(exc))

    # --- Hazard mapping (Tasks 3-5) ---
    def _read_number(self, variable, name, number_type=float):
        """Return the number typed in an input box, or raise a clear error."""
        text = variable.get().strip().replace(",", ".")  # accept 0,5 as well as 0.5
        try:
            return number_type(text)
        except ValueError:
            kind = "a whole number" if number_type is int else "a number"
            raise ValueError(f"{name} must be {kind}, not '{text}'") from None

    def _load_map(self, folder, keyword=None):
        """Load the .tif file from a subfolder of the data folder."""
        return load_raster(find_tif(Path(self.data_dir.get()) / folder, keyword))

    def _make_binary_map(self):
        """Task 3: return the 0/1 map of the affected area."""
        threshold = self._read_number(self.nh_threshold, "Hazard threshold")
        return make_binary_map(self._load_map("Natural_hazard_image"), threshold)

    def _save_hazard_map(self, hazard_map, title, file_name, color, labels):
        """Show a 0/1 map, save it at 600 dpi and write its area in the status box."""
        with plt.ion():  # keeps the main window usable while the map is open
            path = plot_binary_map(hazard_map, title, Path(self.output_dir.get()) / file_name,
                                   color=color, labels=labels)
        pixels, area_km2 = count_area(hazard_map)
        self.log(f"{title}: {pixels} pixels = {area_km2:.2f} km²\n  Saved: {path}")

    def run_binary_map(self):
        """Button for task 3: map of the affected area."""
        try:
            self.log("Making the affected area map, this takes a few seconds...")
            self._save_hazard_map(self._make_binary_map(), "Affected area", "binary_map.png",
                                  "black", ("Not affected", "Affected"))
        except Exception as error:
            messagebox.showerror("Tasks 3-5", str(error))

    def run_landslide_flood_maps(self):
        """Button for tasks 4-5: split the affected area and export both maps."""
        try:
            self.log("Making the landslide and flash flood maps, this takes a few seconds...")
            # An empty box switches the flat slope rule off
            flat_slope = None
            if self.flat_slope.get().strip():
                flat_slope = self._read_number(self.flat_slope, "Flat slope")

            landslide, flash_flood = classify_hazards(
                self._make_binary_map(),
                self._load_map("Land_surface_data", "slope"),
                self._load_map("Land_surface_data", "stream"),
                min_stream_order=self._read_number(self.min_stream_order, "Min stream order", int),
                max_flood_slope=self._read_number(self.max_flood_slope, "Max flood slope"),
                flat_slope=flat_slope,
                buffer_pixels=self._read_number(self.buffer_pixels, "Stream buffer", int),
            )
            self._save_hazard_map(landslide, "Landslide area", "landslide_map.png",
                                  "saddlebrown", ("No landslide", "Landslide"))
            self._save_hazard_map(flash_flood, "Flash flood area", "flash_flood_map.png",
                                  "royalblue", ("No flash flood", "Flash flood"))
        except Exception as error:
            messagebox.showerror("Tasks 3-5", str(error))

    def _load_rainfall_df(self):
            rain_dir = Path(self.data_dir.get()) / "Rainfall_images"
            return rainfall_processing(str(rain_dir))

    def run_plot_rainfall(self):
        df = self._load_rainfall_df()
        with plt.ion():  # keeps the main window usable while the plot is open
            plot_av_rainfall(df["date"], df["average_precipitation"])
        self.log(f"Plotted the daily rainfall of {len(df)} days.")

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

    # --- Helpers ---
    def _browse_data(self):
        folder = filedialog.askdirectory(initialdir=self.data_dir.get())
        if folder:
            self.data_dir.set(folder)

    def _browse_output(self):
        folder = filedialog.askdirectory(initialdir=self.output_dir.get())
        if folder:
            self.output_dir.set(folder)

    def log(self, message):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")
        self.root.update_idletasks()



if __name__ == "__main__":
    root = tk.Tk()
    HazardAnalysisGUI(root)
    root.mainloop()