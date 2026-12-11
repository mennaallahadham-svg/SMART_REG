
import simpy


def update_station_capacity(station, new_capacity):
    if new_capacity < 1:
        print("At least one employee must remain!")
        return False

    # Save the time accumulated using the old employee count
    station.record_capacity_time()

    station.resource._capacity = new_capacity
    station.employees = new_capacity
    station.resource._trigger_put(None)

    return True


def employee_absence(station, employee_count=1):
    if employee_count <= 0:
        print("Invalid employee absence!")
        return

    new_capacity = station.employees - employee_count

    if update_station_capacity(station, new_capacity):
        print("\n!!! EMPLOYEE ABSENCE EVENT !!!")
        print("Station:", station.name)
        print("Employees Absent:", employee_count)
        print("Remaining Employees:", station.employees)


def open_extra_desk(station, employees=1):
    if employees <= 0:
        print("Invalid number of employees!")
        return

    new_capacity = station.employees + employees

    if update_station_capacity(station, new_capacity):
        print("\n!!! EXTRA DESK OPENED !!!")
        print("Station:", station.name)
        print("Additional Employees:", employees)
        print("Total Employees:", station.employees)


def student_rush(env, stations, student_count, tracker=None):
    if student_count <= 0:
        print("Invalid number of additional students!")
        return

    print("\n!!! STUDENT RUSH EVENT !!!")
    print("Additional Students:", student_count)

    for student_id in range(1001, 1001 + student_count):
        env.process(
            student_rush_process(
                env, student_id, stations, tracker
            )
        )


def student_rush_process(env, student_id, stations, tracker=None):
    journey = [
        "Reception",
        "Registration",
        "Payment",
        "Confirmation"
    ]

    if tracker is not None:
        tracker.register(student_id)

    print(f"\nStudent {student_id} joined during the rush!")

    for station_name in journey:
        station = stations[station_name]

        if tracker is not None:
            tracker.update(
                student_id,
                station=station_name,
                status="Waiting"
            )

        yield env.process(station.serve(student_id, tracker))

        if tracker is not None:
            tracker.update(
                student_id,
                station=station_name,
                status="Moving"
            )

    if tracker is not None:
        tracker.update(
            student_id,
            station="Completed",
            status="Completed",
            completed=True
        )

    print(f"\nStudent {student_id} completed registration!")


def schedule_event(env, event_time, event_function, *args):
    if event_time < env.now:
        raise ValueError("Event time cannot be in the past.")

    def scheduled_process():
        yield env.timeout(event_time - env.now)

        print(
            f"\n\n===== SCHEDULED EVENT AT "
            f"TIME {env.now:.1f} ====="
        )

        event_function(*args)

    return env.process(scheduled_process())
