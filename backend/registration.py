
from backend.database import SessionLocal
from backend.models import (
    Student,
    Course,
    Registration,
    CoursePrerequisite,
    CourseSchedule
)


MAX_CREDITS = 18


# Convert HH:MM into minutes
def to_minutes(time_string):

    hours, minutes = map(int, time_string.split(":"))

    return hours * 60 + minutes


# Check schedule conflicts
def check_schedule_conflict(db, student_id, course_id):

    new_schedules = db.query(CourseSchedule).filter_by(
        course_id=course_id
    ).all()

    existing_registrations = db.query(Registration).filter(
        Registration.student_id == student_id,
        Registration.status.in_(["Confirmed", "Completed"])
    ).all()

    for registration in existing_registrations:

        existing_schedules = db.query(CourseSchedule).filter_by(
            course_id=registration.course_id
        ).all()

        for new_schedule in new_schedules:

            for old_schedule in existing_schedules:

                if new_schedule.day == old_schedule.day:

                    new_start = to_minutes(new_schedule.start_time)
                    new_end = to_minutes(new_schedule.end_time)

                    old_start = to_minutes(old_schedule.start_time)
                    old_end = to_minutes(old_schedule.end_time)

                    if new_start < old_end and old_start < new_end:

                        old_course = db.query(Course).filter_by(
                            id=registration.course_id
                        ).first()

                        return (
                            True,
                            old_course.name,
                            new_schedule.day
                        )

    return False, None, None


# Register a student in a course
def register_student(student_id, course_id):

    db = SessionLocal()

    try:

        # Check student
        student = db.query(Student).filter_by(
            id=student_id
        ).first()

        if student is None:
            print("Error: Student not found!")
            return

        # Check course
        course = db.query(Course).filter_by(
            id=course_id
        ).first()

        if course is None:
            print("Error: Course not found!")
            return

        # Check prerequisites
        prerequisites = db.query(CoursePrerequisite).filter_by(
            course_id=course_id
        ).all()

        for item in prerequisites:

            completed_course = db.query(Registration).filter_by(
                student_id=student_id,
                course_id=item.prerequisite_course_id,
                status="Completed"
            ).first()

            if completed_course is None:

                required_course = db.query(Course).filter_by(
                    id=item.prerequisite_course_id
                ).first()

                print("\nRegistration Rejected!")
                print("You must complete:", required_course.name)
                return

        # Check duplicate registration
        existing = db.query(Registration).filter_by(
            student_id=student_id,
            course_id=course_id
        ).first()

        if existing is not None:
            print("Error: Student already registered!")
            return

        # Check course capacity
        registered_count = db.query(Registration).filter_by(
            course_id=course_id
        ).count()

        if registered_count >= course.capacity:
            print("Error: Course is full!")
            return

        # Check schedule conflict
        conflict, old_course_name, conflict_day = check_schedule_conflict(
            db,
            student_id,
            course_id
        )

        if conflict:

            print("\nRegistration Rejected!")
            print("Schedule Conflict Detected!")
            print("New Course:", course.name)
            print("Conflicting Course:", old_course_name)
            print("Day:", conflict_day)

            return

        # Calculate current credits
        current_courses = db.query(Course).join(
            Registration,
            Registration.course_id == Course.id
        ).filter(
            Registration.student_id == student_id,
            Registration.status.in_(["Confirmed", "Completed"])
        ).all()

        current_credits = sum(
            item.credits or 0 for item in current_courses
        )

        # Check maximum credits
        if current_credits + (course.credits or 0) > MAX_CREDITS:
            print("Error: Maximum credit hours exceeded!")
            return

        # Save registration
        registration = Registration(
            student_id=student_id,
            course_id=course_id,
            status="Confirmed"
        )

        db.add(registration)
        db.commit()

        print("\nRegistration successful!")
        print("Student:", student.name)
        print("Course:", course.name)
        print("Current Credits:", current_credits + (course.credits or 0))
        print("Status: Confirmed")

    except Exception as error:
        db.rollback()
        print("Error:", error)

    finally:
        db.close()


# Show all registrations
def show_registrations():

    db = SessionLocal()

    try:

        registrations = db.query(Registration).all()

        print("\n===== REGISTRATION LIST =====")

        for registration in registrations:

            student = db.query(Student).filter_by(
                id=registration.student_id
            ).first()

            course = db.query(Course).filter_by(
                id=registration.course_id
            ).first()

            print("Registration ID:", registration.id)
            print("Student:", student.name)
            print("Course:", course.name)
            print("Status:", registration.status)
            print("----------------------")

    finally:
        db.close()


# Run the program
if __name__ == "__main__":

    register_student(
        student_id=1,
        course_id=2
    )

    show_registrations()


