import csv
import matplotlib.pyplot as plt
from scipy.interpolate import make_interp_spline
import numpy as np

def read_csv_data(file_name):
    """Read data from a CSV file with directional information."""
    timestamps = []
    green_times = []
    right_passed = []
    down_passed = []
    left_passed = []
    up_passed = []
    wait_times = []

    try:
        with open(file_name, mode="r") as file:
            reader = csv.DictReader(file)
            for row in reader:
                timestamps.append(row["Timestamp"])
                green_times.append(int(row["Green Time"]))
                right_passed.append(int(row.get("Right Passed", 0)))
                down_passed.append(int(row.get("Down Passed", 0)))
                left_passed.append(int(row.get("Left Passed", 0)))
                up_passed.append(int(row.get("Up Passed", 0)))
                wait_times.append(float(row.get("Avg Waiting Time", 0)))
    except FileNotFoundError:
        print(f"Warning: {file_name} not found. Make sure simulation.py has been run.")
        return None, None, None, None, None, None, None, None
    
    return timestamps, green_times, right_passed, down_passed, left_passed, up_passed, wait_times, green_times

def plot_comparison():
    """Plot vehicles passed per direction and waiting times for both modes."""
    
    # Read both CSV files
    ts_rel, gt_rel, right_rel, down_rel, left_rel, up_rel, wait_rel, _ = read_csv_data("traffic_data_relative.csv")
    ts_fixed, gt_fixed, right_fixed, down_fixed, left_fixed, up_fixed, wait_fixed, _ = read_csv_data("traffic_data_fixed.csv")
    
    if ts_rel is None or ts_fixed is None:
        print("Error: Could not read CSV files. Please run simulation.py first.")
        return
    
    # Create figure with 2 subplots
    fig, axes = plt.subplots(1, 2, figsize=(14, 6), dpi=85)
    
    # Common indices for x-axis
    indices_rel = list(range(len(right_rel)))
    indices_fixed = list(range(len(right_fixed)))
    
    # ========== PLOT 1: Total Vehicles Passed (Relative vs Fixed) ==========
    # Compute total vehicles per second across all directions for each cycle
    total_vps_rel = [(right_rel[i] + down_rel[i] + left_rel[i] + up_rel[i]) / max(gt_rel[i], 1) for i in range(len(right_rel))]
    total_vps_fixed = [(right_fixed[i] + down_fixed[i] + left_fixed[i] + up_fixed[i]) / max(gt_fixed[i], 1) for i in range(len(right_fixed))]

    # Smooth total curves for relative
    if len(indices_rel) > 3:
        spl_total_rel = make_interp_spline(indices_rel, total_vps_rel, k=3)
        indices_smooth = np.linspace(min(indices_rel), max(indices_rel), 300)
        total_vps_rel_smooth = spl_total_rel(indices_smooth)
    else:
        indices_smooth = indices_rel
        total_vps_rel_smooth = total_vps_rel

    # Smooth total curves for fixed
    if len(indices_fixed) > 3:
        spl_total_fixed = make_interp_spline(indices_fixed, total_vps_fixed, k=3)
        indices_smooth_f = np.linspace(min(indices_fixed), max(indices_fixed), 300)
        total_vps_fixed_smooth = spl_total_fixed(indices_smooth_f)
    else:
        indices_smooth_f = indices_fixed
        total_vps_fixed_smooth = total_vps_fixed

    # Plot only two lines: Relative vs Fixed
    axes[0].plot(indices_smooth, total_vps_rel_smooth, label="Relative (Adaptive)", color="tab:blue", linestyle='-', linewidth=2)
    axes[0].plot(indices_smooth_f, total_vps_fixed_smooth, label="Fixed (5s)", color="tab:orange", linestyle='--', linewidth=1.8)
    axes[0].set_title("Total Vehicles/Second (Relative vs Fixed)", fontsize=10, fontweight='bold')
    axes[0].set_xlabel("Signal Cycle", fontsize=9)
    axes[0].set_ylabel("Vehicles/Second", fontsize=9)
    axes[0].legend(fontsize=8, loc='best')
    axes[0].grid(True, alpha=0.2, linewidth=0.5)
    axes[0].tick_params(labelsize=8)
    axes[0].autoscale(enable=True, axis='both', tight=True)
    
    # ========== PLOT 2: Average Waiting Time ==========
    # Create smooth curves for waiting times
    if len(indices_rel) > 3:
        spl_wait_rel = make_interp_spline(indices_rel, wait_rel, k=3)
        wait_rel_smooth = spl_wait_rel(indices_smooth)
    else:
        wait_rel_smooth = wait_rel
    
    if len(indices_fixed) > 3:
        spl_wait_fixed = make_interp_spline(indices_fixed, wait_fixed, k=3)
        wait_fixed_smooth = spl_wait_fixed(indices_smooth_f)
    else:
        wait_fixed_smooth = wait_fixed
    
    axes[1].plot(indices_smooth, wait_rel_smooth, label="Relative (Density-Based)", color="green", linestyle='-', linewidth=1.8, alpha=0.85)
    axes[1].plot(indices_smooth_f, wait_fixed_smooth, label="Fixed (Constant 5 sec)", color="red", linestyle='-', linewidth=1.8, alpha=0.85)
    axes[1].set_title("Average Waiting Time Per Cycle", fontsize=10, fontweight='bold')
    axes[1].set_xlabel("Signal Cycle", fontsize=9)
    axes[1].set_ylabel("Waiting Time (seconds)", fontsize=9)
    axes[1].legend(fontsize=8, loc='best')
    axes[1].grid(True, alpha=0.2, linewidth=0.5)
    axes[1].tick_params(labelsize=8)
    axes[1].autoscale(enable=True, axis='both', tight=True)
    
    plt.tight_layout(pad=1.5)
    
    # Print summary statistics
    print("\n" + "="*60)
    print("TRAFFIC SIMULATION COMPARISON REPORT")
    print("="*60)
    
    # Calculate totals from all directions
    total_vehicles_rel = sum(right_rel) + sum(down_rel) + sum(left_rel) + sum(up_rel)
    total_vehicles_fixed = sum(right_fixed) + sum(down_fixed) + sum(left_fixed) + sum(up_fixed)
    total_green_rel = sum(gt_rel)
    total_green_fixed = sum(gt_fixed)
    avg_wait_rel = sum(wait_rel) / len(wait_rel) if len(wait_rel) > 0 else 0
    avg_wait_fixed = sum(wait_fixed) / len(wait_fixed) if len(wait_fixed) > 0 else 0
    
    avg_efficiency_rel = total_vehicles_rel / total_green_rel if total_green_rel > 0 else 0
    avg_efficiency_fixed = total_vehicles_fixed / total_green_fixed if total_green_fixed > 0 else 0
    
    print(f"\nRELATIVE MODE (Density-Based):")
    print(f"  Total Vehicles Passed: {total_vehicles_rel}")
    print(f"  Total Green Time: {total_green_rel} seconds")
    print(f"  Avg Efficiency: {avg_efficiency_rel:.3f} vehicles/second")
    print(f"  Avg Waiting Time: {avg_wait_rel:.2f} seconds")
    
    print(f"\nFIXED MODE (Constant 5-second):")
    print(f"  Total Vehicles Passed: {total_vehicles_fixed}")
    print(f"  Total Green Time: {total_green_fixed} seconds")
    print(f"  Avg Efficiency: {avg_efficiency_fixed:.3f} vehicles/second")
    print(f"  Avg Waiting Time: {avg_wait_fixed:.2f} seconds")
    
    improvement = ((avg_efficiency_rel - avg_efficiency_fixed) / avg_efficiency_fixed * 100) if avg_efficiency_fixed > 0 else 0
    print(f"\nEFFICIENCY IMPROVEMENT: {improvement:.1f}%")
    
    if improvement > 0:
        print(f"✓ RELATIVE MODE IS BETTER AND MORE OPTIMAL")
    elif improvement < 0:
        print(f"✓ FIXED MODE IS BETTER")
    else:
        print(f"~ BOTH MODES ARE EQUIVALENT")
    
    print("="*60 + "\n")
    
    plt.show()

if __name__ == "__main__":
    plot_comparison()
