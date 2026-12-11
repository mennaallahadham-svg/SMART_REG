
# SMART REG – University Registration Simulator

## 1. Project Overview
SMART REG is a University Registration Simulator designed to simulate the process students follow when registering for university courses.

The system combines a registration management system with a discrete-event simulation and an interactive dashboard with 3D visualization.

## 2. Project Objectives
- Simulate the university registration process.
- Manage student registration and course information.
- Simulate queues and waiting times at university service stations.
- Measure employee performance and station utilization.
- Compare different staffing configurations.
- Visualize simulation results through an interactive dashboard and 3D campus.

## 3. Main Features
- Student and course management.
- Course registration and prerequisite checking.
- Schedule conflict detection.
- Credit-hour limit validation.
- Student payment tracking.
- Final registration confirmation.
- Four simulation stations:
  - Reception
  - Registration
  - Payment
  - Confirmation
- Employee and queue management.
- Simulation events such as employee absence, additional employees, and student rush.
- Real-time simulation monitoring.
- Interactive dashboard with charts and statistics.
- 3D university visualization.
- Before-and-after staffing comparison.
- JSON simulation report export.

## 4. Technologies Used
- Python
- SQLite
- SQLAlchemy
- SimPy
- FastAPI
- Uvicorn
- HTML
- CSS
- JavaScript
- Three.js
- Chart.js

## 5. Project Structure
```text
SMART_REG/
├── backend/
├── simulation/
├── frontend/
│   ├── index.html
│   ├── visualization.html
│   ├── css/
│   └── js/
├── visualization/
├── database/
├── reports/
├── tests/
├── requirements.txt
└── README.md
```

## 6. Installation

Make sure Python is installed.

Open PowerShell or the VS Code terminal inside the project folder.

Install the required packages:

```bash
pip install -r requirements.txt
```

## 7. Running the Project

From the SMART_REG project root, run:

```bash
python -m uvicorn backend.api:app --reload
```

Open the following links in your browser:

- Dashboard: http://127.0.0.1:8000/app/
- 3D Visualization: http://127.0.0.1:8000/app/visualization.html
- API Documentation: http://127.0.0.1:8000/docs
- Health Check: http://127.0.0.1:8000/health

## 8. Simulation Stations

The simulation contains four service stations:

1. Reception – receives arriving students.
2. Registration – handles course registration.
3. Payment – processes student payments.
4. Confirmation – completes the registration process.

Each station has employees, a queue, and performance statistics.

## 9. Performance Metrics

The system measures:

- Average waiting time.
- Maximum queue length.
- Employee utilization.
- Number of students served.
- Total completed students.
- Simulation time.
- Completion rate.

## 10. Staffing Comparison

SMART REG supports comparing station performance before and after changing the number of employees.

In one tested Registration station experiment:

| Metric | Before | After |
|---|---:|---:|
| Employees | 1 | 2 |
| Average Waiting Time | 42.35 min | 6.53 min |
| Maximum Queue | 15 | 5 |
| Employee Utilization | 95.24% | 83.33% |

The experiment showed that increasing the number of registration employees reduced waiting time and queue length.

## 11. Simulation Report

The system can export simulation results as a JSON report containing:

- Simulation status.
- Total students.
- Completed students.
- Completion rate.
- Average waiting time.
- Simulation time.
- Station performance statistics.
- Baseline comparison results, when available.

## 12. Project Status

The main backend, simulation engine, API, interactive dashboard, 3D visualization, and staffing comparison have been implemented and tested.

Final documentation and submission checks are in progress.
