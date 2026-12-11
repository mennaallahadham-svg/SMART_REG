
import asyncio
import traceback

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from simulation.live_engine import build_live_simulation
from simulation.statistics import calculate_station_statistics


app = FastAPI(
    title="SMART REG - University Registration Simulator",
    description="University Registration Simulation API",
    version="1.4"
)


class SimulationConfig(BaseModel):
    student_count: int = 50
    arrival_interval: float = 2

    reception_employees: int = 3
    reception_service_time: float = 2

    registration_employees: int = 4
    registration_service_time: float = 6

    payment_employees: int = 2
    payment_service_time: float = 3

    confirmation_employees: int = 1
    confirmation_service_time: float = 1

    enable_events: bool = True
    rush_students: int = 5


simulation = None
stations = None
tracker = None
simulation_task = None

simulation_status = "Ready"
simulation_error = None
simulation_statistics = None

simulation_config = SimulationConfig().model_dump()


def create_simulation():
    global simulation, stations, tracker, simulation_statistics

    simulation, stations, tracker = build_live_simulation(
        simulation_config
    )

    simulation_statistics = None


create_simulation()


async def run_simulation():
    global simulation_status, simulation_error
    global simulation_statistics

    try:
        while simulation_status == "Running":

            if simulation.peek() == float("inf"):
                simulation_status = "Completed"

                simulation_statistics = calculate_station_statistics(
                    stations,
                    simulation.now
                )

                print("Simulation completed successfully!")
                break

            simulation.step()
            await asyncio.sleep(0.05)

    except asyncio.CancelledError:
        raise

    except Exception:
        simulation_status = "Error"
        simulation_error = traceback.format_exc()

        print("\n========== SIMULATION ERROR ==========")
        print(simulation_error)
        print("======================================\n")


@app.get("/")
def home():
    return {
        "message": "SMART REG API is running!",
        "status": "Online"
    }


@app.get("/health")
def health_check():
    return {
        "status": "Healthy",
        "simulation_status": simulation_status
    }


@app.post("/simulation/start")
async def start_simulation(config: SimulationConfig = None):
    global simulation_status
    global simulation_task
    global simulation_config
    global simulation_error

    if simulation_status in ["Running", "Paused"]:
        raise HTTPException(
            status_code=400,
            detail="Simulation is already running or paused."
        )

    if config is not None:
        simulation_config = config.model_dump()

    create_simulation()

    simulation_error = None
    simulation_status = "Running"

    simulation_task = asyncio.create_task(run_simulation())

    return {
        "message": "Simulation started successfully!",
        "status": simulation_status
    }


@app.post("/simulation/pause")
async def pause_simulation():
    global simulation_status

    if simulation_status != "Running":
        raise HTTPException(
            status_code=400,
            detail="Simulation is not running."
        )

    simulation_status = "Paused"

    return {
        "message": "Simulation paused successfully!",
        "status": simulation_status
    }


@app.post("/simulation/resume")
async def resume_simulation():
    global simulation_status
    global simulation_task

    if simulation_status != "Paused":
        raise HTTPException(
            status_code=400,
            detail="Simulation is not paused."
        )

    simulation_status = "Running"
    simulation_task = asyncio.create_task(run_simulation())

    return {
        "message": "Simulation resumed successfully!",
        "status": simulation_status
    }


@app.post("/simulation/reset")
async def reset_simulation():
    global simulation_status
    global simulation_task
    global simulation_error

    if simulation_task is not None and not simulation_task.done():
        simulation_task.cancel()

        try:
            await simulation_task
        except asyncio.CancelledError:
            pass

    simulation_status = "Ready"
    simulation_error = None

    create_simulation()

    return {
        "message": "Simulation reset successfully!",
        "status": simulation_status
    }


@app.get("/simulation/status")
def get_simulation_status():

    station_data = {}

    for key, station in stations.items():

        average_waiting_time = (
            station.total_waiting_time / station.students_served
            if station.students_served > 0
            else 0
        )

        available_employee_time = (
            station.get_available_employee_time(simulation.now)
        )

        utilization = (
            station.total_service_time / available_employee_time * 100
            if available_employee_time > 0
            else 0
        )

        station_data[key] = {
            "employees": station.employees,
            "students_served": station.students_served,
            "average_waiting_time": round(
                average_waiting_time, 2
            ),
            "employee_utilization": round(utilization, 2),
            "available_employee_time": round(
                available_employee_time, 2
            ),
            "max_queue_length": station.max_queue_length
        }

    total_students = simulation_config["student_count"]

    if simulation_config["enable_events"]:
        total_students += simulation_config["rush_students"]

    completed_students = stations["Confirmation"].students_served

    return {
        "status": simulation_status,
        "error": simulation_error,
        "simulation_time": round(simulation.now, 2),
        "total_students": total_students,
        "completed_students": completed_students,
        "stations": station_data,
        "statistics": simulation_statistics,
        "students": tracker.get_all()
    }


app.mount(
    "/app",
    StaticFiles(directory="frontend", html=True),
    name="frontend"
)
