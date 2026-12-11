
from backend.database import SessionLocal
from backend.models import Student, Payment


# Add a payment record
def create_payment(student_id, total_amount):

    db = SessionLocal()

    try:

        # Check student
        student = db.query(Student).filter_by(
            id=student_id
        ).first()

        if student is None:
            print("Error: Student not found!")
            return

        # Check existing payment
        existing_payment = db.query(Payment).filter_by(
            student_id=student_id
        ).first()

        if existing_payment:

            print("Payment record already exists!")
            print("Payment ID:", existing_payment.id)
            return

        # Validate amount
        if total_amount <= 0:
            print("Error: Invalid payment amount!")
            return

        # Create payment
        payment = Payment(
            student_id=student_id,
            total_amount=total_amount,
            paid_amount=0,
            status="Pending"
        )

        db.add(payment)
        db.commit()
        db.refresh(payment)

        print("\nPayment record created successfully!")
        print("Student:", student.name)
        print("Total Amount:", payment.total_amount)
        print("Paid Amount:", payment.paid_amount)
        print("Status:", payment.status)

    except Exception as error:

        db.rollback()
        print("Error:", error)

    finally:
        db.close()


# Record a payment
def make_payment(student_id, amount):

    db = SessionLocal()

    try:

        payment = db.query(Payment).filter_by(
            student_id=student_id
        ).first()

        if payment is None:
            print("Error: Payment record not found!")
            return

        if amount <= 0:
            print("Error: Invalid payment amount!")
            return

        remaining = payment.total_amount - payment.paid_amount

        if remaining <= 0:
            print("Payment is already completed!")
            return

        if amount > remaining:
            print("Error: Amount exceeds remaining balance!")
            print("Remaining Amount:", remaining)
            return

        payment.paid_amount += amount

        if payment.paid_amount == payment.total_amount:
            payment.status = "Paid"

        else:
            payment.status = "Partially Paid"

        db.commit()

        print("\nPayment successful!")
        print("Total Amount:", payment.total_amount)
        print("Paid Amount:", payment.paid_amount)
        print("Remaining Amount:",
              payment.total_amount - payment.paid_amount)
        print("Payment Status:", payment.status)

    except Exception as error:

        db.rollback()
        print("Error:", error)

    finally:
        db.close()


# Show payment details
def show_payment(student_id):

    db = SessionLocal()

    try:

        payment = db.query(Payment).filter_by(
            student_id=student_id
        ).first()

        if payment is None:
            print("No payment record found!")
            return

        student = db.query(Student).filter_by(
            id=student_id
        ).first()

        print("\n===== PAYMENT DETAILS =====")

        print("Student:", student.name)
        print("Student ID:", student_id)
        print("Total Amount:", payment.total_amount)
        print("Paid Amount:", payment.paid_amount)

        print("Remaining Amount:",
              payment.total_amount - payment.paid_amount)

        print("Status:", payment.status)

    finally:
        db.close()


# Run the program
if __name__ == "__main__":

    # Create payment record for Test Student
    create_payment(
        student_id=2,
        total_amount=10000
    )

    # Show payment details
    show_payment(student_id=2)
