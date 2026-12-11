
import simpy

from simulation.stations import create_university_stations
from simulation.student_process import student_generator
from simulation.tracking import StudentTracker

from simulation.events import (
    employee_absence,
    open_extra_desk,
    student_rush,
    schedule_event
)


def build_live_simulation(config):
    """
    Build a live SimPy environment.
    Returns environment, stations and student tracker.
    """

    env = simpy.Environment()
    tracker = StudentTracker()

    stations = create_university_stations(
        env,

        reception_employees=config.get("reception_employees", 2),
        reception_service_time=config.get("reception_service_time", 2),

        registration_employees=config.get("registration_employees", 2),
        registration_service_time=config.get("registration_service_time", 5),

        payment_employees=config.get("payment_employees", 1),
        payment_service_time=config.get("payment_service_time", 3),

        confirmation_employees=config.get("confirmation_employees", 1),
        confirmation_service_time=config.get("confirmation_service_time", 1)
    )

    student_count = config.get("student_count", 50)
    arrival_interval = config.get("arrival_interval", 2)
    rush_students = config.get("rush_students", 0)
    enable_events = config.get("enable_events", True)

    env.process(
        student_generator(
            env,
            student_count,
            stations,
            arrival_interval,
            tracker
        )
    )

    if enable_events:
        schedule_event(
            env,
            5,
            employee_absence,
            stations["Registration"],
            1
        )

        schedule_event(
            env,
            10,
            open_extra_desk,
            stations["Payment"],
            1
        )

        if rush_students > 0:
            schedule_event(
                env,
                15,
                student_rush,
                env,
                stations,
                rush_students,
                tracker
            )

    return env, stations, tracker


if __name__ == "__main__":
    test_config = {
        "student_count": 10,
        "arrival_interval": 2,
        "reception_employees": 3,
        "reception_service_time": 2,
        "registration_employees": 4,
        "registration_service_time": 6,
        "payment_employees": 2,
        "payment_service_time": 3,
        "confirmation_employees": 1,
        "confirmation_service_time": 1,
        "enable_events": True,
        "rush_students": 2
    }

    env, stations, tracker = build_live_simulation(test_config)

    print("\nSMART REG - LIVE ENGINE TEST")
    print("Simulation created successfully!")
    print("Initial simulation time:", env.now)
    print("Next event time:", env.peek())

    print("\nProcessing the first 30 events...")

    for _ in range(30):
        if env.peek() == float("inf"):
            break
        env.step()

    print("\nLive engine test completed!")
    print("Current simulation time:", env.now)
    print("Next event time:", env.peek())
    print("Tracked students:", len(tracker.get_all()))
