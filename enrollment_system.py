"""
Exercise: School Enrollment System
Module 3 | Lesson 8 | ~35 min

Objective:
  Build a school database with both a one-to-many relationship
  (Department -> Teacher -> Course) and a many-to-many relationship
  (Course <-> Student), using SQLAlchemy's relationship() and an
  association table.
"""

from sqlalchemy import (
    create_engine, String, Integer, ForeignKey, Table, Column, select
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session
from typing import List

engine = create_engine("sqlite:///:memory:", echo=False)


class Base(DeclarativeBase):
    pass


# ── Association table for the many-to-many relationship between students and courses ──
student_courses = Table(
    "student_courses",
    Base.metadata,
    Column("student_id", Integer, ForeignKey("students.id"), primary_key=True),
    Column("course_id",  Integer, ForeignKey("courses.id"), primary_key=True),
)


# ── Department model ─────────────────────────────────────────────────────────
class Department(Base):
    __tablename__ = "departments"
    id = mapped_column(Integer, primary_key=True)
    name = mapped_column(String, unique=True, nullable=False)
    teachers = relationship("Teacher", back_populates="department")


# ── Teacher model ───────────────────────────────────────────────────────────
class Teacher(Base):
    __tablename__ = "teachers"
    
    id = mapped_column(Integer, primary_key=True)
    name = mapped_column(String, nullable=False)
    department_id = mapped_column(Integer, ForeignKey("departments.id"))
    department = relationship("Department", back_populates="teachers")
    courses = relationship("Course", back_populates="teacher")


# ── Course model ────────────────────────────────────────────────────────────
class Course(Base):
    __tablename__ = "courses"
    id = mapped_column(Integer, primary_key=True)
    title = mapped_column(String, nullable=False)
    teacher_id = mapped_column(Integer, ForeignKey("teachers.id"))
    teacher = relationship("Teacher", back_populates="courses")
    students = relationship("Student", secondary=student_courses, back_populates="courses")


# ── Student model ───────────────────────────────────────────────────────────
class Student(Base):
    __tablename__ = "students"
    id = mapped_column(Integer, primary_key=True)
    name = mapped_column(String, nullable=False)
    email = mapped_column(String, unique=True, nullable=False)
    courses = relationship("Course", secondary=student_courses, back_populates="students")


# ── Test block ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        # ── Seed: 2+ departments, 4+ teachers, 5+ courses ────────────────────
        cs   = Department(name="Computer Science")
        math = Department(name="Mathematics")
        session.add_all([cs, math])
        session.flush()

        t1 = Teacher(name="Dr. Alice Park",   department_id=cs.id)
        t2 = Teacher(name="Prof. Bob Chen",   department_id=cs.id)
        t3 = Teacher(name="Dr. Carol White",  department_id=math.id)
        t4 = Teacher(name="Prof. Dan Rivera", department_id=math.id)
        session.add_all([t1, t2, t3, t4])
        session.flush()

        c1 = Course(title="Intro to Python", teacher_id=t1.id)
        c2 = Course(title="Data Structures",  teacher_id=t1.id)
        c3 = Course(title="Web Development",  teacher_id=t2.id)
        c4 = Course(title="Calculus I",       teacher_id=t3.id)
        c5 = Course(title="Linear Algebra",   teacher_id=t4.id)
        session.add_all([c1, c2, c3, c4, c5])
        session.flush()

        # ── Seed: 6+ students with various enrollments ───────────────────────
        s1 = Student(name="Zoe Adams",   email="zoe@school.edu")
        s2 = Student(name="Raj Patel",   email="raj@school.edu")
        s3 = Student(name="Nina Brown",  email="nina@school.edu")
        s4 = Student(name="Marco Diaz",  email="marco@school.edu")
        s5 = Student(name="Yuki Tanaka", email="yuki@school.edu")
        s6 = Student(name="Olu Okafor",  email="olu@school.edu")
        session.add_all([s1, s2, s3, s4, s5, s6])
        session.flush()

        # Enroll students in courses using the relationship 
        s1.courses.append(c1)
        s1.courses.append(c2)
        s2.courses.append(c2)
        s2.courses.append(c3)
        s3.courses.append(c3)
        s3.courses.append(c4)
        s4.courses.append(c4)
        s4.courses.append(c5)
        s5.courses.append(c1)
        s5.courses.append(c5)
        s6.courses.append(c2)
        s6.courses.append(c3)
        s1.courses.append(c3)
        s2.courses.append(c4)
        s3.courses.append(c5)
        s4.courses.append(c1)
        s5.courses.append(c2)
        s6.courses.append(c4)
        session.commit()

    # ── Demo 1: each department and its teachers ────────────────────────────
    print("=== Departments and Teachers ===")
    for department in session.query(Department).all():
        print(f"\nDepartment: {department.name}")
        for teacher in department.teachers:
            print(f"  Teacher: {teacher.name}")
    

    # ── Demo 2: each teacher and the courses they teach ─────────────────────
    print("\n=== Teachers and Their Courses ===")
    for teacher in session.query(Teacher).all():
        print(f"\nTeacher: {teacher.name}")
        for course in teacher.courses:
            print(f"  Course: {course.title}")

    # ── Demo 3: each course with its enrolled students ──────────────────────
    print("\n=== Courses and Enrolled Students ===")
    for course in session.query(Course).all():
        print(f"\nCourse: {course.title}")
        for student in course.students:
            print(f"  Student: {student.name}")

    # ── Demo 4: each student and the courses they're enrolled in ────────────
    print("\n=== Students and Their Courses ===")
    for student in session.query(Student).all():
        print(f"\nStudent: {student.name}")
        for course in student.courses:
            print(f"  Course: {course.title}")

    # ── Demo 5: any course with more than 3 students ────────────────────────
    print("\n=== Courses With More Than 3 Students ===")
    for course in session.query(Course).all():
        if len(course.students) > 3:
            print(f"Course: {course.title} has {len(course.students)} students")
    
#OUTPUT:
#=== Departments and Teachers ===

#Department: Computer Science
#  Teacher: Dr. Alice Park
#  Teacher: Prof. Bob Chen

#Department: Mathematics
#  Teacher: Dr. Carol White
#  Teacher: Prof. Dan Rivera

#=== Teachers and Their Courses ===

#Teacher: Dr. Alice Park
#  Course: Intro to Python
#  Course: Data Structures

#Teacher: Prof. Bob Chen
#  Course: Web Development

#Teacher: Dr. Carol White
#  Course: Calculus I

#Teacher: Prof. Dan Rivera
#  Course: Linear Algebra

#=== Courses and Enrolled Students ===

#Course: Intro to Python
#  Student: Zoe Adams
#  Student: Yuki Tanaka
#  Student: Marco Diaz

#Course: Data Structures
#  Student: Zoe Adams
#  Student: Raj Patel
#  Student: Olu Okafor
#  Student: Yuki Tanaka

#Course: Web Development
#  Student: Raj Patel
#  Student: Nina Brown
#  Student: Olu Okafor
#  Student: Zoe Adams

#Course: Calculus I
#  Student: Nina Brown
#  Student: Marco Diaz
#  Student: Raj Patel
#  Student: Olu Okafor

#Course: Linear Algebra
#  Student: Marco Diaz
#  Student: Yuki Tanaka
#  Student: Nina Brown

#=== Students and Their Courses ===

#Student: Zoe Adams
#  Course: Intro to Python
#  Course: Data Structures
#  Course: Web Development

#Student: Raj Patel
#  Course: Data Structures
#  Course: Web Development
#  Course: Calculus I

#Student: Nina Brown
#  Course: Web Development
#  Course: Calculus I
#  Course: Linear Algebra

#Student: Marco Diaz
#  Course: Intro to Python
#  Course: Calculus I
#  Course: Linear Algebra

#Student: Yuki Tanaka
#  Course: Intro to Python
#  Course: Data Structures
#  Course: Linear Algebra

#Student: Olu Okafor
#  Course: Data Structures
#  Course: Web Development
#  Course: Calculus I

#=== Courses With More Than 3 Students ===
#Course: Data Structures has 4 students
#Course: Web Development has 4 students
#Course: Calculus I has 4 students