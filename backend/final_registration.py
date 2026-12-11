
from datetime import datetime
from uuid import uuid4

from backend.database import SessionLocal

from backend.models import (
    Student,
    Payment,
    Registration,
    FinalRegistration
)


# Confirm student's final registration
def confirm_registration(student_id):

    db = SessionLocal()

    try:

        # Check student
        student = db.query(Student).filter_by(
            id=student_id
        ).first()

        if student is None:
            print("Error: Student not found!")
            return

        # Check payment
        payment = db.query(Payment).filter_by(
            student_id=student_id
        ).first()

        if payment is None:

            print("\nRegistration Rejected!")
            print("No payment record found!")
            return

        if payment.status != "Paid":

            print("\nRegistration Rejected!")
            print("Payment is not completed!")
            print("Payment Status:", payment.status)
            print(
                "Remaining Amount:",
                payment.total_amount - payment.paid_amount
            )
            return

        # Check existing final registration
        existing = db.query(FinalRegistration).filter_by(
            student_id=student_id
        ).first()

        if existing:

            print("\nStudent is already confirmed!")
            print("Confirmation Code:", existing.confirmation_code)
            return

        # Check registered courses
        registrations = db.query(Registration).filter(
            Registration.student_id == student_id,
            Registration.status.in_(["Confirmed", "Completed"])
        ).all()

        if not registrations:

            print("\nRegistration Rejected!")
            print("Student has no registered courses!")
            return

        # Generate confirmation code
        confirmation_code = "SMART-" + uuid4().hex[:8].upper()

        # Create final registration
        final_record = FinalRegistration(
            student_id=student_id,
            confirmation_code=confirmation_code,
            status="Confirmed",
            confirmed_at=datetime.now().isoformat(
                timespec="seconds"
            )
        )

        db.add(final_record)
        db.commit()
        db.refresh(final_record)

        print("\n===================================")
        print("     FINAL REGISTRATION SUCCESS")
        print("===================================")

        print("Student:", student.name)
        print("Student ID:", student.id)
        print("Payment Status:", payment.status)
        print("Registered Courses:", len(registrations))
        print("Confirmation Code:", final_record.confirmation_code)
        print("Registration Status:", final_record.status)
        print("Confirmed At:", final_record.confirmed_at)

        print("===================================")

    except Exception as error:

        db.rollback()
        print("Error:", error)

    finally:
        db.close()


# Show final registration
def show_final_registration(student_id):

    db = SessionLocal()

    try:

        record = db.query(FinalRegistration).filter_by(
            student_id=student_id
        ).first()

        if record is None:
            print("No final registration found!")
            return

        print("\n===== FINAL REGISTRATION DETAILS =====")
        print("Confirmation Code:", record.confirmation_code)
        print("Status:", record.status)
        print("Confirmed At:", record.confirmed_at)

    finally:
        db.close()


# Run the program
if __name__ == "__main__":

    confirm_registration(student_id=2)

    show_final_registration(student_id=2)
