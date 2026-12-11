
class StudentTracker:
    """Stores the live state of every student in the simulation."""

    def __init__(self):
        self.students = {}

    def register(self, student_id):
        self.students[str(student_id)] = {
            "student_id": student_id,
            "station": "University Entrance",
            "status": "Arriving",
            "waiting_time": 0,
            "completed": False
        }

    def update(self, student_id, station=None, status=None,
               waiting_time=None, completed=None):
        key = str(student_id)

        if key not in self.students:
            self.register(student_id)

        student = self.students[key]

        if station is not None:
            student["station"] = station

        if status is not None:
            student["status"] = status

        if waiting_time is not None:
            student["waiting_time"] = round(waiting_time, 2)

        if completed is not None:
            student["completed"] = completed

    def get_all(self):
        return list(self.students.values())

    def reset(self):
        self.students.clear()
