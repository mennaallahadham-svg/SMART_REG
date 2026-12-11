
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    UniqueConstraint
)

from backend.database import Base


# ==============================
# Students Table
# ==============================

class Student(Base):

    __tablename__ = "students"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True)
    level = Column(Integer)


# ==============================
# Courses Table
# ==============================

class Course(Base):

    __tablename__ = "courses"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    capacity = Column(Integer)
    credits = Column(Integer)


# ==============================
# Registrations Table
# ==============================

class Registration(Base):

    __tablename__ = "registrations"

    id = Column(Integer, primary_key=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id")
    )

    course_id = Column(
        Integer,
        ForeignKey("courses.id")
    )

    status = Column(String, default="Pending")


# ==============================
# Course Prerequisites Table
# ==============================

class CoursePrerequisite(Base):

    __tablename__ = "course_prerequisites"

    id = Column(Integer, primary_key=True)

    course_id = Column(
        Integer,
        ForeignKey("courses.id"),
        nullable=False
    )

    prerequisite_course_id = Column(
        Integer,
        ForeignKey("courses.id"),
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "course_id",
            "prerequisite_course_id"
        ),
    )


# ==============================
# Course Schedule Table
# ==============================

class CourseSchedule(Base):

    __tablename__ = "course_schedules"

    id = Column(Integer, primary_key=True)

    course_id = Column(
        Integer,
        ForeignKey("courses.id"),
        nullable=False
    )

    day = Column(String, nullable=False)
    start_time = Column(String, nullable=False)
    end_time = Column(String, nullable=False)
    room = Column(String)


# ==============================
# Student Payments Table
# ==============================

class Payment(Base):

    __tablename__ = "payments"

    id = Column(Integer, primary_key=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False
    )

    total_amount = Column(Integer, nullable=False)
    paid_amount = Column(Integer, default=0)
    status = Column(String, default="Pending")


# ==============================
# Final Registration Table
# ==============================

class FinalRegistration(Base):

    __tablename__ = "final_registrations"

    id = Column(Integer, primary_key=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False,
        unique=True
    )

    confirmation_code = Column(
        String,
        unique=True,
        nullable=False
    )

    status = Column(
        String,
        default="Confirmed"
    )

    confirmed_at = Column(String)



