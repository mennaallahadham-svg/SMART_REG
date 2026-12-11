
from backend.database import SessionLocal
from backend.models import Course, CoursePrerequisite


# Add a prerequisite to a course
def add_prerequisite(course_id, prerequisite_course_id):

    db = SessionLocal()

    try:
        # Find the main course
        course = db.query(Course).filter_by(
            id=course_id
        ).first()

        # Find the prerequisite course
        prerequisite = db.query(Course).filter_by(
            id=prerequisite_course_id
        ).first()

        if course is None or prerequisite is None:
            print("Error: Course not found!")
            return

        if course_id == prerequisite_course_id:
            print("Error: A course cannot require itself!")
            return

        # Check if prerequisite already exists
        existing = db.query(CoursePrerequisite).filter_by(
            course_id=course_id,
            prerequisite_course_id=prerequisite_course_id
        ).first()

        if existing:
            print("Prerequisite already exists!")
            return

        # Save prerequisite
        new_prerequisite = CoursePrerequisite(
            course_id=course_id,
            prerequisite_course_id=prerequisite_course_id
        )

        db.add(new_prerequisite)
        db.commit()

        print("\nPrerequisite added successfully!")
        print(course.name, "requires", prerequisite.name)

    except Exception as error:
        db.rollback()
        print("Error:", error)

    finally:
        db.close()


# Show all prerequisites
def show_prerequisites():

    db = SessionLocal()

    try:
        prerequisites = db.query(CoursePrerequisite).all()

        print("\n===== COURSE PREREQUISITES =====")

        for item in prerequisites:

            course = db.query(Course).filter_by(
                id=item.course_id
            ).first()

            prerequisite = db.query(Course).filter_by(
                id=item.prerequisite_course_id
            ).first()

            print(course.name, "requires", prerequisite.name)

    finally:
        db.close()


# Run the program
if __name__ == "__main__":

    # Advanced Python requires Python Programming
    add_prerequisite(
        course_id=3,
        prerequisite_course_id=1
    )

    show_prerequisites()


