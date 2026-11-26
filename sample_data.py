"""Create deterministic, fictional sample students and attendance records.

Safe to run repeatedly: existing student IDs and per-day attendance records
are left unchanged. The script uses the public functions in database.py.
"""
from database import (
    add_student,
    get_attendance_by_student,
    get_students,
    init_db,
    save_attendance,
)

# All names and identifiers below are fictional test data.
STUDENTS = [
    (f"DEMO{i:03d}", name, class_name)
    for i, (name, class_name) in enumerate([
        ("آرمان نمونه", "12-A"), ("بهار آزمایشی", "12-A"),
        ("پارسا فرضی", "12-A"), ("ترانه ساختگی", "12-A"),
        ("کیان تمرینی", "12-A"), ("رها نمونه", "12-A"),
        ("سام آزمایشی", "12-A"), ("نیلوفر فرضی", "12-A"),
        ("ماهان ساختگی", "12-A"), ("یسنا تمرینی", "12-A"),
        ("بردیا نمونه", "11-B"), ("درسا آزمایشی", "11-B"),
        ("امیرعلی فرضی", "11-B"), ("هلیا ساختگی", "11-B"),
        ("طاها تمرینی", "11-B"), ("آوا نمونه", "11-B"),
        ("شایان آزمایشی", "11-B"), ("النا فرضی", "11-B"),
        ("پارمیس ساختگی", "11-B"), ("رادین تمرینی", "11-B"),
    ], start=1)
]

# Three different dates provide a mix of present, absent, and late records.
DATES = ("2026-11-16", "2026-11-17", "2026-11-18")
STATUSES = ("present", "absent", "late")


def seed(db_path=None):
    """Initialize the selected database and add missing demo data."""
    init_db(db_path)
    existing_students = {row[0] for row in get_students(db_path)}

    added_students = 0
    for student_id, full_name, class_name in STUDENTS:
        if student_id not in existing_students:
            if add_student(student_id, full_name, class_name, db_path):
                added_students += 1

    added_attendance = 0
    for index, (student_id, _name, _class_name) in enumerate(STUDENTS):
        existing_dates = {
            row[0] for row in get_attendance_by_student(student_id, db_path)
        }
        for day_index, attendance_date in enumerate(DATES):
            if attendance_date in existing_dates:
                continue
            record = {
                "student_id": student_id,
                "attendance_date": attendance_date,
                "status": STATUSES[(index + day_index) % len(STATUSES)],
                "source": "manual",
            }
            if save_attendance(record, db_path):
                added_attendance += 1

    return {
        "students_total": len(get_students(db_path)),
        "students_added": added_students,
        "attendance_added": added_attendance,
    }


if __name__ == "__main__":
    print(seed())
