
import simpy


class UniversityStation:

    def __init__(self, env, name, employees, service_time):
        self.env = env
        self.name = name
        self.employees = employees
        self.service_time = service_time

        self.resource = simpy.Resource(
            env,
            capacity=employees
        )

        self.total_waiting_time = 0
        self.students_served = 0
        self.total_service_time = 0
        self.max_queue_length = 0

        # Track employee availability over simulation time
        self.last_capacity_change_time = env.now
        self.total_available_employee_time = 0

    def record_capacity_time(self):
        elapsed_time = self.env.now - self.last_capacity_change_time

        self.total_available_employee_time += (
            self.employees * elapsed_time
        )

        self.last_capacity_change_time = self.env.now

    def get_available_employee_time(self, total_time):
        elapsed_time = total_time - self.last_capacity_change_time

        return (
            self.total_available_employee_time
            + self.employees * elapsed_time
        )

    def serve(self, student_id, tracker=None):

        arrival_time = self.env.now

        if tracker is not None:
            tracker.update(
                student_id,
                station=self.name,
                status="Waiting"
            )

        print(
            f"Student {student_id} arrived at {self.name} "
            f"at time {self.env.now}"
        )

        with self.resource.request() as request:

            self.max_queue_length = max(
                self.max_queue_length,
                len(self.resource.queue)
            )

            yield request

            waiting_time = self.env.now - arrival_time
            self.total_waiting_time += waiting_time

            if tracker is not None:
                tracker.update(
                    student_id,
                    station=self.name,
                    status="Being Served",
                    waiting_time=waiting_time
                )

            print(
                f"Student {student_id} is being served at "
                f"{self.name}. Waiting time: {waiting_time}"
            )

            yield self.env.timeout(self.service_time)

            self.students_served += 1
            self.total_service_time += self.service_time

            print(
                f"Student {student_id} finished at {self.name} "
                f"at time {self.env.now}"
            )

            return waiting_time


def create_university_stations(
    env,
    reception_employees=2,
    reception_service_time=2,
    registration_employees=2,
    registration_service_time=5,
    payment_employees=1,
    payment_service_time=3,
    confirmation_employees=1,
    confirmation_service_time=1
):

    stations = {

        "Reception": UniversityStation(
            env, "Reception",
            reception_employees, reception_service_time
        ),

        "Registration": UniversityStation(
            env, "Registration",
            registration_employees, registration_service_time
        ),

        "Payment": UniversityStation(
            env, "Payment",
            payment_employees, payment_service_time
        ),

        "Confirmation": UniversityStation(
            env, "Confirmation",
            confirmation_employees, confirmation_service_time
        )

    }

    return stations
