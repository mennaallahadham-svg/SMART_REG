
from backend.database import SessionLocal
from backend.models import Student, Course, Registration


# Mark a course as completed
def complete_course(student_id, course_id):

    db = SessionLocal()

    try:
        student = db.query(Student).filter_by(
            id=student_id
        ).first()

        course = db.query(Course).filter_by(
            id=course_id
        ).first()

        if student is None or course is None:
            print("Error: Student or Course not found!")
            return

        registration = db.query(Registration).filter_by(
            student_id=student_id,
            course_id=course_id
        ).first()

        if registration is None:
            print("Error: Student is not registered in this course!")
            return

        if registration.status == "Completed":
            print("Course is already completed!")
            return

        registration.status = "Completed"

        db.commit()

        print("\nCourse completed successfully!")
        print("Student:", student.name)
        print("Course:", course.name)
        print("New Status:", registration.status)

    except Exception as error:
        db.rollback()
        print("Error:", error)

    finally:
        db.close()


# Run the program
if __name__ == "__main__":

    # Mark Python Programming as completed for Menna
    complete_course(
        student_id=1,
        course_id=1
    )
