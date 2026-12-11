
from backend.database import SessionLocal
from backend.models import (
    Student,
    Course,
    Registration,
    CoursePrerequisite
)

from backend.registration import check_schedule_conflict


MAX_CREDITS = 18


# Show academic advice for a student
def show_academic_advice(student_id):

    db = SessionLocal()

    try:

        # Find student
        student = db.query(Student).filter_by(
            id=student_id
        ).first()

        if student is None:
            print("Error: Student not found!")
            return

        print("\n===================================")
        print("       SMART REG - ACADEMIC ADVISOR")
        print("===================================")

        print("Student Name:", student.name)
        print("Student ID:", student.id)
        print("Academic Level:", student.level)

        # Get completed courses
        completed = db.query(Registration).filter_by(
            student_id=student_id,
            status="Completed"
        ).all()

        print("\n===== COMPLETED COURSES =====")

        if completed:
            for item in completed:
                course = db.query(Course).filter_by(
                    id=item.course_id
                ).first()

                print("-", course.name)
        else:
            print("No completed courses yet.")

        # Get current registrations
        current = db.query(Registration).filter_by(
            student_id=student_id,
            status="Confirmed"
        ).all()

        current_credits = 0

        print("\n===== CURRENT REGISTRATIONS =====")

        if current:
            for item in current:
                course = db.query(Course).filter_by(
                    id=item.course_id
                ).first()

                print("-", course.name)

                if course:
                    current_credits += course.credits or 0
        else:
            print("No current registrations.")

        print("\nCurrent Credit Hours:", current_credits)
        print("Maximum Credit Hours:", MAX_CREDITS)

        # Check all courses
        courses = db.query(Course).all()

        recommended_courses = []
        unavailable_courses = []

        for course in courses:

            # Check if student already registered
            existing = db.query(Registration).filter_by(
                student_id=student_id,
                course_id=course.id
            ).first()

            if existing:
                continue

            # Check prerequisites
            prerequisites = db.query(CoursePrerequisite).filter_by(
                course_id=course.id
            ).all()

            missing_prerequisites = []

            for item in prerequisites:

                completed_prerequisite = db.query(
                    Registration
                ).filter_by(
                    student_id=student_id,
                    course_id=item.prerequisite_course_id,
                    status="Completed"
                ).first()

                if completed_prerequisite is None:

                    required_course = db.query(Course).filter_by(
                        id=item.prerequisite_course_id
                    ).first()

                    if required_course:
                        missing_prerequisites.append(
                            required_course.name
                        )

            if missing_prerequisites:

                unavailable_courses.append(
                    (
                        course.name,
                        "Missing prerequisite: "
                        + ", ".join(missing_prerequisites)
                    )
                )

                continue

            # Check course capacity
            registered_count = db.query(Registration).filter_by(
                course_id=course.id
            ).count()

            if registered_count >= course.capacity:

                unavailable_courses.append(
                    (course.name, "Course is full")
                )

                continue

            # Check schedule conflict
            conflict, old_course_name, conflict_day = (
                check_schedule_conflict(
                    db,
                    student_id,
                    course.id
                )
            )

            if conflict:

                unavailable_courses.append(
                    (
                        course.name,
                        "Schedule conflict with "
                        + old_course_name
                        + " on "
                        + conflict_day
                    )
                )

                continue

            # Check maximum credit hours
            if current_credits + (course.credits or 0) > MAX_CREDITS:

                unavailable_courses.append(
                    (course.name, "Maximum credit hours exceeded")
                )

                continue

            # Course is suitable for the student
            recommended_courses.append(course)

        # Display recommendations
        print("\n===== RECOMMENDED COURSES =====")

        if recommended_courses:

            for course in recommended_courses:

                print("\nCourse:", course.name)
                print("Credits:", course.credits)
                print("Available Seats:", course.capacity)

        else:
            print("No suitable courses available.")

        # Display unavailable courses and reasons
        print("\n===== COURSES NOT AVAILABLE =====")

        if unavailable_courses:

            for course_name, reason in unavailable_courses:

                print("\nCourse:", course_name)
                print("Reason:", reason)

        else:
            print("All courses are available!")

        print("\n===================================")
        print("       ADVISOR REPORT COMPLETED")
        print("===================================")

    except Exception as error:

        print("Error:", error)

    finally:
        db.close()


# Run the program
if __name__ == "__main__":

    show_academic_advice(student_id=2)
