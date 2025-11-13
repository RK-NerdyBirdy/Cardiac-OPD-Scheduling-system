# Cardiac Hospital OPD Queue Manager

A priority-based patient queue management system for cardiac hospital outpatient departments (OPD). This application uses intelligent scoring algorithms and aging mechanisms to ensure critical patients are seen promptly while preventing indefinite waiting times.

![Python Version](https://img.shields.io/badge/python-3.7%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)

## Features

### Intelligent Priority System
- **Dynamic Severity Scoring** (0-100 scale) based on:
  - Heart rate (bradycardia/tachycardia detection)
  - Blood pressure (hypertensive crisis detection)
  - Cholesterol and blood sugar levels
  - Chest pain intensity (0-3 scale)
  - Age-related risk factors
  - Previous cardiac history

### Aging Mechanism
- Prevents patient starvation in the queue
- Automatically increases priority as waiting time increases
- Updates all waiting patients' priorities when a patient is processed
- Configurable aging factor (default: 0.5)

### Risk Categorization
- **CRITICAL** (Score ≥ 70): 25 minutes consultation
- **HIGH** (Score ≥ 50): 20 minutes consultation
- **MODERATE** (Score ≥ 30): 15 minutes consultation
- **LOW** (Score < 30): 10 minutes consultation

### Data Management
- Export patient data to JSON and CSV formats
- Track all patients and processed patients separately
- Maintains complete audit trail with timestamps

### Batch Simulation
- Pre-configured 12 patient dataset for testing
- Add patients in batches of 3
- Demonstrates aging mechanism in real-time

## Installation and Usage

### Option 1: Download Pre-built Executable (Easiest)

**For Windows Users:**

1. Download the latest release from the [Releases](https://github.com/yourusername/cardiac-opd-manager/dist) page
2. Extract the ZIP file to your desired location
3. Double-click `Cardiac_OPD_Manager.exe` to run
4. No Python installation required!

**For Mac/Linux Users:**

1. Download the appropriate executable for your platform from [Releases](https://github.com/yourusername/cardiac-opd-manager/dist)
2. Make it executable (Mac/Linux only):
   ```bash
   chmod +x Cardiac_OPD_Manager
   ```
3. Run the application:
   ```bash
   ./Cardiac_OPD_Manager
   ```

The `patient_data` folder will be created automatically on first run.

### Option 2: Run from Source (For Developers)

## Installation

### Prerequisites
- Python 3.7 or higher
- tkinter (usually included with Python)

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/RK-NerdyBirdy/Cardiac-OPD-Scheduling-system.git
cd cardiac-opd-manager
```

2. **Create patient_data directory**
```bash
mkdir patient_data
```

3. **Run the application**
```bash
python cardiac_queue_manager.py
```

No additional dependencies required! The application uses only Python standard library modules.


## Usage Guide

### Adding Patients Manually

1. Fill in all patient information fields:
   - Patient ID (unique identifier)
   - Name
   - Age
   - Heart Rate (bpm)
   - Systolic/Diastolic Blood Pressure (mmHg)
   - Cholesterol (mg/dL)
   - Blood Sugar (mg/dL)
   - Chest Pain (0-3 scale)
   - Previous Heart Issues (checkbox)

2. Click **"Add to Queue"** button

3. View the automatically calculated:
   - Risk level
   - Severity score
   - Estimated consultation time

### Using Batch Simulation

1. Click "Add 3 Patients" to add a batch of 3 pre-configured patients
2. Process some patients using **"Next Patient"**
3. Add another batch to see the aging mechanism in action
4. Repeat up to 4 times (12 total patients)

### Processing Patients

1. Click **"Next Patient"** to call the highest priority patient
2. The system automatically:
   - Removes the patient from the queue
   - Updates waiting times for all remaining patients
   - Recalculates priorities based on new waiting times
   - Displays consultation time needed

### Viewing Queue Status

- **"Refresh Queue"** button updates the display
- Queue shows patients ordered by priority
- Each entry displays:
  - Patient name and ID
  - Risk category and severity score
  - Current waiting time
  - Estimated consultation time
  - Key vital signs

### Saving Data

Click **"Save Data"** to export:
- `patient_data/patients_data.json` - Complete patient records
- `patient_data/patients_data.csv` - CSV format for analysis

## Severity Score Algorithm

```
Base Score = 0

Heart Rate:
  - <60 bpm (Bradycardia): +15 points
  - >100 bpm (Tachycardia): +0-20 points

Blood Pressure:
  - >180/120 mmHg (Crisis): +25 points
  - >140/90 mmHg (Hypertension): +15 points

Cholesterol:
  - >240 mg/dL: +10 points
  - >200 mg/dL: +5 points

Blood Sugar:
  - >180 mg/dL: +10 points
  - <70 mg/dL: +8 points

Chest Pain:
  - Scale 0-3: +(0-30) points

Age:
  - >65 years: +8 points
  - >50 years: +5 points

Previous Heart Issues: +10 points

Final Score = min(Total, 100)
```

## Priority Queue Formula

```
Priority = 100 - Severity Score - (Waiting Time × Aging Factor)
```

Lower priority values are processed first. As waiting time increases, the priority value decreases, moving the patient up in the queue.

## Project Structure

```
cardiac-opd-manager/
│
├── cardiac_queue_manager.py    # Main application file
├── patient_data/                # Data export directory (auto-created)
│   ├── patients_data.json      # JSON export (auto-generated)
│   └── patients_data.csv       # CSV export (auto-generated)
├── dist/                        # Compiled executables (after build)
│   └── Cardiac_OPD_Manager.exe # Windows executable
├── README.md                    # This file
├── COMPILE.md                   # Compilation instructions
└── LICENSE                      # MIT License
```

## Use Cases

- **Hospital OPD Management**: Prioritize cardiac patients efficiently
- **Emergency Triage**: Rapid assessment and queue management
- **Medical Training**: Demonstrate priority queue algorithms
- **Healthcare Analytics**: Study patient flow and waiting times
- **Algorithm Research**: Test aging mechanisms in priority queues

## Technical Details

### Data Structures
- **Min-Heap Priority Queue**: O(log n) insertion and extraction
- **Dataclass**: Type-safe patient records
- **Dynamic Priority**: Recalculated on each update

### Key Classes
- `Patient`: Stores patient data and calculates severity
- `PriorityQueueWithAging`: Manages queue with aging mechanism
- `CardiacQueueManager`: Main GUI application

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes:

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Medical Disclaimer

This software is for **educational and administrative purposes only**. It should not be used as the sole basis for medical decision-making. Always consult qualified healthcare professionals for patient care decisions.


## Acknowledgments

- Priority queue algorithms based on healthcare triage systems
- Aging mechanism inspired by CPU scheduling algorithms
- Built with Python's tkinter for cross-platform compatibility

---

**Star this repository if you find it helpful!**