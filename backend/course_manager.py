
from backend.database import SessionLocal
from backend.models import Course


# Function to add a new course
def add_course(name, capacity, credits):

    db = SessionLocal()

    try:
        # Check if course already exists
        existing = db.query(Course).filter_by(
            name=name
        ).first()

        if existing:
            print("Course already exists!")
            print("Course ID:", existing.id)
            return

        # Create new course
        course = Course(
            name=name,
            capacity=capacity,
            credits=credits
        )

        db.add(course)
        db.commit()
        db.refresh(course)

        print("\nCourse added successfully!")
        print("Course ID:", course.id)
        print("Course Name:", course.name)

    except Exception as error:
        db.rollback()
        print("Error:", error)

    finally:
        db.close()


# Function to show all courses
def show_courses():

    db = SessionLocal()

    try:
        courses = db.query(Course).all()

        print("\n===== COURSES LIST =====")

        for course in courses:
            print("ID:", course.id)
            print("Name:", course.name)
            print("Capacity:", course.capacity)
            print("Credits:", course.credits)
            print("----------------------")

    finally:
        db.close()


# Run the program
if __name__ == "__main__":

    # Add Advanced Python
    add_course(
        name="Advanced Python",
        capacity=30,
        credits=3
    )

    # Show all courses
    show_courses()



