
import simpy


# =================================
# SMART REG - SIMULATION ENGINE
# =================================


# Simulation Statistics
total_waiting_time = 0
completed_students = 0
waiting_times = []


# Student Process
def student_process(env, student_id, registration_office, service_time):

    global total_waiting_time
    global completed_students

    arrival_time = env.now

    print(
        f"Time {env.now:.1f}: Student {student_id} arrived at university."
    )

    # Request registration service
    with registration_office.request() as request:

        # Wait until an employee is available
        yield request

        waiting_time = env.now - arrival_time

        waiting_times.append(waiting_time)
        total_waiting_time += waiting_time

        print(
            f"Time {env.now:.1f}: Student {student_id} started registration."
        )

        if waiting_time > 0:
            print(
                f"Student {student_id} waited {waiting_time:.1f} minutes."
            )

        # Registration service
        yield env.timeout(service_time)

        completed_students += 1

        print(
            f"Time {env.now:.1f}: Student {student_id} completed registration."
        )


# Generate Student Arrivals
def student_generator(
    env,
    student_count,
    registration_office,
    arrival_interval,
    service_time
):

    for student_id in range(1, student_count + 1):

        # First student arrives immediately
        if student_id > 1:
            yield env.timeout(arrival_interval)

        env.process(
            student_process(
                env,
                student_id,
                registration_office,
                service_time
            )
        )


# Main Simulation Function
def run_simulation(
    student_count=10,
    employees=2,
    arrival_interval=2,
    service_time=5
):

    global total_waiting_time
    global completed_students
    global waiting_times

    # Validate inputs
    if student_count <= 0:
        print("Error: Student count must be greater than zero.")
        return

    if employees <= 0:
        print("Error: Employees must be greater than zero.")
        return

    if arrival_interval <= 0 or service_time <= 0:
        print("Error: Time values must be greater than zero.")
        return

    # Reset statistics
    total_waiting_time = 0
    completed_students = 0
    waiting_times = []

    # Create simulation environment
    env = simpy.Environment()

    # Create registration office
    registration_office = simpy.Resource(
        env,
        capacity=employees
    )

    print("\n====================================")
    print("       SMART REG SIMULATION")
    print("====================================")

    print("Number of Students:", student_count)
    print("Registration Employees:", employees)
    print("Arrival Interval:", arrival_interval, "minutes")
    print("Service Time:", service_time, "minutes")

    print("\n===== SIMULATION STARTED =====\n")

    # Start student arrivals
    env.process(
        student_generator(
            env,
            student_count,
            registration_office,
            arrival_interval,
            service_time
        )
    )

    # Run simulation
    env.run()

    # Calculate statistics
    average_waiting_time = (
        total_waiting_time / completed_students
        if completed_students > 0
        else 0
    )

    print("\n====================================")
    print("       SIMULATION RESULTS")
    print("====================================")

    print("Total Students:", student_count)
    print("Completed Students:", completed_students)

    print(
        "Average Waiting Time:",
        round(average_waiting_time, 2),
        "minutes"
    )

    print(
        "Total Simulation Time:",
        round(env.now, 2),
        "minutes"
    )

    print("====================================")


# Run Simulation
if __name__ == "__main__":

    run_simulation(
        student_count=10,
        employees=2,
        arrival_interval=2,
        service_time=5
    )
