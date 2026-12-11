
from backend.database import SessionLocal
from backend.models import Course, CourseSchedule


# Add a course schedule
def add_schedule(course_id, day, start_time, end_time, room):

    db = SessionLocal()

    try:
        # Check if course exists
        course = db.query(Course).filter_by(
            id=course_id
        ).first()

        if course is None:
            print("Error: Course not found!")
            return

        # Validate time format
        try:
            start = start_time.split(":")
            end = end_time.split(":")

            start_minutes = int(start[0]) * 60 + int(start[1])
            end_minutes = int(end[0]) * 60 + int(end[1])

            if not (
                0 <= int(start[0]) <= 23
                and 0 <= int(start[1]) <= 59
                and 0 <= int(end[0]) <= 23
                and 0 <= int(end[1]) <= 59
            ):
                print("Error: Invalid time!")
                return

            if end_minutes <= start_minutes:
                print("Error: End time must be after start time!")
                return

        except (ValueError, IndexError):
            print("Error: Use HH:MM time format!")
            return

        schedule = CourseSchedule(
            course_id=course_id,
            day=day,
            start_time=start_time,
            end_time=end_time,
            room=room
        )

        db.add(schedule)
        db.commit()

        print("\nSchedule added successfully!")
        print("Course:", course.name)
        print("Day:", day)
        print("Time:", start_time, "-", end_time)
        print("Room:", room)

    except Exception as error:
        db.rollback()
        print("Error:", error)

    finally:
        db.close()


# Show all schedules
def show_schedules():

    db = SessionLocal()

    try:
        schedules = db.query(CourseSchedule).all()

        print("\n===== COURSE SCHEDULES =====")

        for item in schedules:

            course = db.query(Course).filter_by(
                id=item.course_id
            ).first()

            print("Course:", course.name)
            print("Day:", item.day)
            print("Time:", item.start_time, "-", item.end_time)
            print("Room:", item.room)
            print("----------------------")

    finally:
        db.close()


# Run the program
if __name__ == "__main__":

    # Python Programming
    add_schedule(
        course_id=1,
        day="Sunday",
        start_time="10:00",
        end_time="12:00",
        room="A101"
    )

    # Database Systems
    add_schedule(
        course_id=2,
        day="Sunday",
        start_time="11:00",
        end_time="13:00",
        room="A102"
    )

    # Advanced Python
    add_schedule(
        course_id=3,
        day="Monday",
        start_time="10:00",
        end_time="12:00",
        room="B201"
    )

    show_schedules()
