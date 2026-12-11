
from backend.database import SessionLocal
from backend.models import Student


# Function to add a new student
def add_student(name, email, level):

    db = SessionLocal()

    try:
        student = Student(
            name=name,
            email=email,
            level=level
        )

        db.add(student)
        db.commit()
        db.refresh(student)

        print("Student added successfully!")
        print("Student ID:", student.id)
        print("Name:", student.name)

    except Exception as error:
        db.rollback()
        print("Error:", error)

    finally:
        db.close()


# Function to show all students
def show_students():

    db = SessionLocal()

    try:
        students = db.query(Student).all()

        print("\n===== STUDENTS LIST =====")

        for student in students:
            print("ID:", student.id)
            print("Name:", student.name)
            print("Email:", student.email)
            print("Level:", student.level)
            print("----------------------")

    finally:
        db.close()


# Run the program
if __name__ == "__main__":

    show_students()
