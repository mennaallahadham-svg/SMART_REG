
from simulation.tracking import StudentTracker


def student_journey(env, student_id, stations, tracker=None):

    total_waiting_time = 0

    # Register student in tracker
    if tracker is not None:
        tracker.register(student_id)

    print(f"\nStudent {student_id} entered the university.")

    # Student journey through university stations
    journey = [
        "Reception",
        "Registration",
        "Payment",
        "Confirmation"
    ]

    for station_name in journey:

        station = stations[station_name]

        # Update student status before entering station
        if tracker is not None:
            tracker.update(
                student_id,
                station=station_name,
                status="Waiting",
                waiting_time=total_waiting_time
            )

        print(
            f"Student {student_id} is going to {station_name}"
        )

        # Serve student and get waiting time
        waiting_time = yield env.process(
            station.serve(student_id, tracker)
        )

        # Accumulate waiting time across all stations
        total_waiting_time += waiting_time

        # Update tracker after finishing station
        if tracker is not None:
            tracker.update(
                student_id,
                station=station_name,
                status="Moving",
                waiting_time=total_waiting_time
            )

    # Student completed the full journey
    if tracker is not None:
        tracker.update(
            student_id,
            station="Completed",
            status="Completed",
            waiting_time=total_waiting_time,
            completed=True
        )

    print(
        f"Student {student_id} completed the university journey."
    )

    print(
        f"Total waiting time: {total_waiting_time}"
    )


def student_generator(
    env,
    student_count,
    stations,
    arrival_interval,
    tracker=None
):

    for student_id in range(1, student_count + 1):

        if student_id > 1:
            yield env.timeout(arrival_interval)

        env.process(
            student_journey(
                env,
                student_id,
                stations,
                tracker
            )
        )
