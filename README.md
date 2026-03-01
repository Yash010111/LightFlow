# Traffic Management System - AI-Powered Adaptive Signal Control

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Pygame](https://img.shields.io/badge/Pygame-2.0+-green.svg)](https://www.pygame.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CSV Analytics](https://img.shields.io/badge/Analytics-CSV%20Export-orange.svg)](#)

## 📋 Project Description

**Traffic Management System** is an intelligent traffic simulation platform that leverages adaptive AI algorithms to dynamically control traffic signal timings based on real-time vehicle density. Perfect for urban planners, traffic engineers, and researchers studying intelligent transportation systems.

### Key Capabilities:
- **Adaptive Signal Control**: Automatic green light duration adjustment based on traffic density
- **Fixed vs Relative Modes**: Compare fixed timing vs dynamic relative timing strategies
- **Real-time Simulation**: Visual simulation of traffic flow at a 4-way intersection
- **Performance Analytics**: CSV export with detailed metrics on throughput and waiting times
- **Yellow Light Logic**: Vehicles continue through yellow light for realistic behavior
- **Multi-directional Traffic**: Support for vehicles from all 4 directions (North, South, East, West)

---

## 🛠️ Tech Stack

| Category | Technology |
|----------|-----------|
| **Backend Engine** | Python 3.10+ |
| **Visualization** | Pygame 2.0+ |
| **Data Export** | CSV, Threading |
| **Simulation Timings** | Dynamic Time-based Signals |
| **Analytics** | Real-time Traffic Metrics |
| **Vehicle Types** | Car, Bus, Truck, Bike |

---

## ✨ Features

- ✅ **Adaptive Green Time Calculation**: Intelligent algorithm adjusts signal timing based on waiting vehicles
- ✅ **Fixed Duration Mode**: Compare against traditional 4-5 second fixed timing
- ✅ **Multi-Lane Support**: 3 lanes per direction with collision-free vehicle movement
- ✅ **Real-Time CSV Logging**: Export traffic data for analysis and visualization
- ✅ **Waiting Time Tracking**: Average wait times per cycle
- ✅ **Mode Toggle**: Switch between relative and fixed modes during simulation
- ✅ **Visual Feedback**: Color-coded traffic signals (Red/Yellow/Green)
- ✅ **Performance Metrics**: Track vehicles passed, wait times, and signal states
- ✅ **Thread-Safe Operations**: Concurrent vehicle generation and signal management

---

## 📦 Quick Start

> ⚡ **Get started in 3 minutes!** Run the simulation immediately.

**Prerequisites:**
- Python 3.10+
- Pygame 2.0+
- 4GB+ RAM

**Basic Setup:**
```bash
# Clone/Download the project
cd "Traffic Management System"

# Install dependencies
pip install pygame

# Run the simulation
python simulation.py
```

Simulation runs in interactive window - Click **"Mode: RELATIVE"** button to toggle between modes.

---

## 📸 Screenshots & Visuals

### Simulation User Interface
![Simulation UI](assets/s1.png)

*Real-time 4-way traffic intersection with adaptive signal control, traffic lights, and vehicles in motion*

### Performance Comparison Graph
![Mode Comparison](assets/s2.png)

*Performance analysis comparing Relative (adaptive) mode vs Fixed timing mode across different traffic scenarios*

---

## 🎮 Usage Guide

### 1. Running the Simulation

```bash
python simulation.py
```

**Interactive Controls:**
- Click the **Mode button** (top-left) to toggle between RELATIVE and FIXED modes
- Close window to exit
- Window shows real-time signals and vehicle movement

### 2. Adaptive Algorithm

#### Relative Mode (Dynamic):
```
Waiting Vehicles → Green Time
0                → 2 seconds (minimum)
1-2              → 2 seconds
3-4              → 3 seconds
5-6              → 4 seconds
7-8              → 5 seconds
9+               → 6 seconds (maximum)
```

#### Fixed Mode:
- All green phases: 4 seconds constant
- Yellow phase: 2 seconds constant
- Red phase: Calculated based on cycle

### 3. Analyzing Results

After running, check CSV files:
- `traffic_data_relative.csv` - Relative mode statistics
- `traffic_data_fixed.csv` - Fixed mode statistics

**CSV Columns:**
```
Timestamp, Green Time, Vehicles Passed, Right Passed, Down Passed, 
Left Passed, Up Passed, Avg Waiting Time, Light State
```

### 4. Comparing Performance

```bash
python graph_comparison.py
```

Generate visual comparison charts between modes (if implemented).

---

## 📊 Project Structure

```
Traffic Management System/
├── simulation.py              # Main simulation engine
├── graph_comparison.py        # Analytics & visualization
├── traffic_data_relative.csv  # Relative mode results
├── traffic_data_fixed.csv     # Fixed mode results
├── simulation_results.csv     # Aggregate results
├── README.md                  # This file
│
├── images/                    # Traffic assets
│   ├── bg2.png               # Intersection background
│   ├── signals/               # Traffic light images
│   │   ├── green.png
│   │   ├── yellow.png
│   │   └── red.png
│   ├── right/                # Vehicle sprites
│   │   ├── car.png
│   │   ├── bus.png
│   │   ├── truck.png
│   │   └── bike.png
│   ├── left/
│   ├── up/
│   └── down/
│
└── __pycache__/               # Python cache
```

---

## 🔧 Configuration

**Traffic Parameters** (in `simulation.py`):

```python
# Signal Timings (seconds)
defaultGreen = {0: 10, 1: 10, 2: 10, 3: 10}  # Initial values
defaultYellow = 2  # Yellow light duration
defaultRed = 150   # Red light duration

# Vehicle Properties
speeds = {
    'car': 2.25,
    'bus': 2.8,
    'truck': 2.8,
    'bike': 2.5
}

# Intersection Geometry
stoppingGap = 15    # Gap between stopped vehicles
movingGap = 15      # Gap between moving vehicles
```

**Traffic Generation** (in `generateVehicles()`):
```python
# 70% horizontal (left/right roads)
# 30% vertical (up/down roads)
# Vehicle spawn rate: 1 per second
```

---

## 📈 Performance Metrics

| Metric | Relative Mode | Fixed Mode |
|--------|---------------|-----------|
| **Algorithm** | Dynamic (traffic-based) | Static (constant) |
| **Typical Green Time** | 2-6 seconds | 4 seconds |
| **Adaptability** | High | None |
| **Predictability** | Variable | Constant |
| **Peak Hour Performance** | Optimized | Standard |

---

## 🧪 Testing & Validation

### Run Simulation Scenarios

```bash
# Standard traffic
python simulation.py

# Generate comparison report
python graph_comparison.py

# For custom analysis
# Edit traffic generation parameters in simulation.py
```

### Key Metrics to Monitor:

1. **Vehicles Passed Per Cycle**: Higher = better throughput
2. **Average Waiting Time**: Lower = better efficiency
3. **Mode Comparison**: Relative typically outperforms Fixed

---

## 📝 CSV Data Format

### Sample Row (traffic_data_relative.csv):
```
2026-03-01 14:30:45,5,12,3,4,2,3,2.15,green
```

**Interpretation:**
- Timestamp: 2026-03-01 14:30:45
- Green Time: 5 seconds
- Vehicles Passed: 12 total
- Direction breakdown: Right(3), Down(4), Left(2), Up(3)
- Avg Wait: 2.15 seconds
- Light State: green

---

## 🎯 Simulation Behavior

### Vehicle Movement Logic:
1. Vehicles spawn in lanes (0-2 per direction)
2. Move toward intersection based on signal state
3. Continue moving on GREEN and YELLOW lights
4. Stop on RED light (unless already crossed)
5. Record crossing time when passing stop line

### Signal Cycle:
```
Direction 0 (Right):  [GREEN] → [YELLOW] → [RED]
Direction 1 (Down):   [RED]              [GREEN] → [YELLOW] → [RED]
Direction 2 (Left):   [RED]                      [GREEN] → [YELLOW] → [RED]
Direction 3 (Up):     [RED]                             [GREEN] → [YELLOW] → [RED]
```

---

## 🐛 Troubleshooting

**Issue: Pygame not found**
```bash
pip install pygame --upgrade
```

**Issue: Image files not loading**
- Ensure `images/` folder exists in project directory
- Check all signal and vehicle PNG files are present

**Issue: CSV files not created**
- Check write permissions in project directory
- Ensure simulation runs for at least 1 full cycle

**Issue: High waiting times**
- Reduce vehicle spawn rate in `generateVehicles()`
- Adjust `calculate_green_time()` parameters

---

## 📚 Algorithm Details

### Adaptive Green Time Calculation

```python
def calculate_green_time(waiting_vehicles):
    """Dynamically allocate green time based on demand"""
    if waiting_vehicles <= 2:
        return 2  # Light traffic
    elif waiting_vehicles <= 4:
        return 3
    elif waiting_vehicles <= 6:
        return 4
    elif waiting_vehicles <= 8:
        return 5
    else:
        return 6  # Heavy traffic
```

**Benefits:**
- Reduces average waiting time during peak hours
- Quick signal changes during low traffic
- Prevents unnecessary long waits

---

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

---

## 👤 Author & Contact

**Yash Paraskar**
- 📧 Email: yashparaskar2@gmail.com
- 🐙 GitHub: [@Yash010111](https://github.com/Yash010111)
- 🔗 LinkedIn: [Yash Paraskar](https://www.linkedin.com/in/yash-paraskar-97a873271/)

### Project Links:
- 🌐 Repository: [GitHub](https://github.com/Yash010111)
- 📖 Project Files: AI-based Traffic Management System

---

## 🙏 Acknowledgments

- Pygame community for excellent graphics library
- Traffic simulation research papers
- Urban planning AI resources

---

## 📌 Changelog

### v1.0.0 (2026-03-01)
- Initial release
- Adaptive signal control algorithm
- Fixed vs Relative mode comparison
- Real-time traffic simulation
- CSV data export
- Yellow light vehicle continuation
- Multi-directional traffic flow

---

**⭐ If this project helped you, please consider giving it a star on GitHub!**

---

*Last Updated: March 1, 2026*
