from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


DATA_FILE = Path("accelerometer_raw.csv")
OUTPUT_DIR = Path("outputs")
AXES = ["accel_x", "accel_y", "accel_z"]
WINDOWS = [5, 25, 50, 100]
SMOOTH_WINDOW = 25


def centered_rolling_mean(series: pd.Series, window: int) -> pd.Series:
	return series.rolling(window=window, center=True, min_periods=1).mean()


def save_figure(fig: plt.Figure, filename: str) -> None:
	OUTPUT_DIR.mkdir(exist_ok=True)
	out_path = OUTPUT_DIR / filename
	fig.savefig(out_path, dpi=150, bbox_inches="tight")
	print(f"Saved plot: {out_path}")
	plt.close(fig)


def print_step_1_checks(df: pd.DataFrame) -> None:
	print("Step 1: Load and inspect")
	print("Shape:", df.shape)
	print("\nHead:")
	print(df.head())
	print("\nDescribe:")
	print(df.describe())

	expected_rows = 50 * 120
	print("\nExpected rows (50 Hz * 120 s):", expected_rows)
	print("Observed rows:", len(df))
	print("Mean accel_z (should be near gravity):", round(float(df["accel_z"].mean()), 4))


def plot_step_2_raw(df: pd.DataFrame) -> None:
	fig, axes = plt.subplots(3, 1, sharex=True, figsize=(12, 8))
	colors = {"accel_x": "#4C72B0", "accel_y": "#55A868", "accel_z": "#C44E52"}

	for ax, column in zip(axes, AXES):
		ax.plot(df["timestamp"], df[column], linewidth=0.9, color=colors[column])
		ax.set_ylabel(column)
		ax.set_title(f"Raw {column}")
		ax.grid(alpha=0.2)

	axes[-1].set_xlabel("timestamp")
	fig.suptitle("Step 2: Raw accelerometer signals", y=1.02)
	fig.tight_layout()
	save_figure(fig, "01_step2_raw_axes.png")


def plot_step_3_smoothed_overlay(df: pd.DataFrame) -> pd.DataFrame:
	fig, axes = plt.subplots(3, 1, sharex=True, figsize=(12, 8))
	colors = {"accel_x": "#4C72B0", "accel_y": "#55A868", "accel_z": "#C44E52"}

	for ax, column in zip(axes, AXES):
		smooth_col = f"{column}_smooth_{SMOOTH_WINDOW}"
		df[smooth_col] = centered_rolling_mean(df[column], SMOOTH_WINDOW)

		ax.plot(df["timestamp"], df[column], linewidth=0.8, alpha=0.3, color=colors[column], label="raw")
		ax.plot(df["timestamp"], df[smooth_col], linewidth=1.5, color=colors[column], label=f"smoothed (window={SMOOTH_WINDOW})")
		ax.set_ylabel(column)
		ax.set_title(f"Raw vs smoothed: {column}")
		ax.grid(alpha=0.2)
		ax.legend(loc="upper right")

	axes[-1].set_xlabel("timestamp")
	fig.suptitle("Step 3: Rolling mean smoothing overlay", y=1.02)
	fig.tight_layout()
	save_figure(fig, "02_step3_raw_vs_smoothed_window25.png")
	return df


def plot_step_4_window_comparison(df: pd.DataFrame) -> None:
	fig, ax = plt.subplots(figsize=(12, 5))
	colors = {5: "#8172B2", 25: "#CCB974", 50: "#64B5CD", 100: "#8C8C8C"}

	ax.plot(df["t_seconds"], df["accel_z"], color="black", alpha=0.2, linewidth=0.8, label="raw accel_z")
	for window in WINDOWS:
		z_smooth = centered_rolling_mean(df["accel_z"], window)
		ax.plot(df["t_seconds"], z_smooth, color=colors[window], linewidth=1.5, label=f"window={window}")

	ax.set_title("Step 4: Z-axis smoothing window comparison")
	ax.set_xlabel("time (s)")
	ax.set_ylabel("accel_z (m/s^2)")
	ax.grid(alpha=0.2)
	ax.legend(loc="upper right")
	fig.tight_layout()
	save_figure(fig, "03_step4_z_window_comparison.png")


def plot_step_5_magnitude_and_events(df: pd.DataFrame) -> pd.DataFrame:
	df["magnitude"] = np.sqrt(df["accel_x"] ** 2 + df["accel_y"] ** 2 + df["accel_z"] ** 2)
	df[f"magnitude_smooth_{SMOOTH_WINDOW}"] = centered_rolling_mean(df["magnitude"], SMOOTH_WINDOW)

	fig, ax = plt.subplots(figsize=(12, 5))
	ax.plot(df["t_seconds"], df[f"magnitude_smooth_{SMOOTH_WINDOW}"], color="#4C72B0", linewidth=1.8, label=f"magnitude smoothed (window={SMOOTH_WINDOW})")
	ax.axhline(9.81, color="#C44E52", linestyle="--", linewidth=1.0, label="gravity = 9.81 m/s^2")

	event_windows = [(29.0, 31.0), (50.0, 60.0), (73.0, 78.0)]
	for start, end in event_windows:
		ax.axvspan(start, end, color="#DD8452", alpha=0.12)

	ax.set_title("Step 5: Magnitude signal with expected event windows")
	ax.set_xlabel("time (s)")
	ax.set_ylabel("|a| (m/s^2)")
	ax.grid(alpha=0.2)
	ax.legend(loc="upper right")
	fig.tight_layout()
	save_figure(fig, "04_step5_magnitude_smoothed_window25.png")

	row = df.iloc[100]
	manual_mag = float(np.sqrt(row["accel_x"] ** 2 + row["accel_y"] ** 2 + row["accel_z"] ** 2))
	code_mag = float(row["magnitude"])
	print("\nRow 100 magnitude check")
	print("accel_x, accel_y, accel_z:", round(float(row["accel_x"]), 4), round(float(row["accel_y"]), 4), round(float(row["accel_z"]), 4))
	print("manual sqrt(x^2 + y^2 + z^2):", round(manual_mag, 6))
	print("code magnitude value:", round(code_mag, 6))
	print("absolute difference:", round(abs(manual_mag - code_mag), 12))

	return df


def main() -> None:
	df = pd.read_csv(DATA_FILE, parse_dates=["timestamp"])
	df["t_seconds"] = (df["timestamp"] - df["timestamp"].iloc[0]).dt.total_seconds()

	print_step_1_checks(df)
	plot_step_2_raw(df)
	df = plot_step_3_smoothed_overlay(df)
	plot_step_4_window_comparison(df)
	plot_step_5_magnitude_and_events(df)


if __name__ == "__main__":
	main()