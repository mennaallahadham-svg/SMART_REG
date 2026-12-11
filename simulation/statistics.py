
# =========================================
# SMART REG - SIMULATION STATISTICS
# =========================================

def calculate_station_statistics(stations, total_time):

    print("\n========================================")
    print("       SMART REG ANALYTICS")
    print("========================================")

    total_students_served = 0
    total_waiting_time = 0
    results = {}

    busiest_station = None
    highest_waiting_time = -1

    for station_name, station in stations.items():

        average_waiting = (
            station.total_waiting_time / station.students_served
            if station.students_served > 0
            else 0
        )

        available_employee_time = (
            station.get_available_employee_time(total_time)
        )

        utilization = (
            station.total_service_time / available_employee_time * 100
            if available_employee_time > 0
            else 0
        )

        total_students_served += station.students_served
        total_waiting_time += station.total_waiting_time

        results[station_name] = {
            "employees": station.employees,
            "students_served": station.students_served,
            "average_waiting_time": round(average_waiting, 2),
            "employee_utilization": round(utilization, 2),
            "max_queue_length": station.max_queue_length,
            "available_employee_time": round(
                available_employee_time, 2
            )
        }

        print("\nStation:", station.name)
        print("-------------------------------")
        print("Employees:", station.employees)
        print("Students Served:", station.students_served)
        print("Average Waiting Time:", round(average_waiting, 2), "minutes")
        print("Employee Utilization:", round(utilization, 2), "%")
        print("Maximum Queue Length:", station.max_queue_length)
        print(
            "Available Employee Time:",
            round(available_employee_time, 2),
            "employee-minutes"
        )

        if average_waiting > highest_waiting_time:
            highest_waiting_time = average_waiting
            busiest_station = station.name

    print("\n========================================")
    print("         OVERALL RESULTS")
    print("========================================")
    print("Total Station Services:", total_students_served)
    print(
        "Total Waiting Time:",
        round(total_waiting_time, 2),
        "minutes"
    )

    if busiest_station:
        print("Highest Average Waiting:", busiest_station)

    print("Total Simulation Time:", round(total_time, 2), "minutes")
    print("========================================")

    return results
