"""Unit tests for database.py; every test uses an isolated temporary SQLite DB."""
import tempfile
import unittest
from pathlib import Path

from database import (
    add_student,
    get_attendance_by_date,
    get_attendance_by_student,
    get_daily_summary,
    get_students,
    init_db,
    save_attendance,
)


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_attendance.db"
        init_db(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def add_demo_student(self, student_id="T001"):
        return add_student(student_id, "نام آزمایشی", "12-A", self.db_path)

    def record(self, student_id="T001", day="2026-11-17",
               status="present", source="manual"):
        return {
            "student_id": student_id,
            "attendance_date": day,
            "status": status,
            "source": source,
        }

    # 1. Registering a new student
    def test_01_register_new_student(self):
        self.assertTrue(self.add_demo_student())
        self.assertEqual(get_students(self.db_path),
                         [("T001", "نام آزمایشی", "12-A")])

    # 2. Duplicate student code
    def test_02_reject_duplicate_student_code(self):
        self.assertTrue(self.add_demo_student())
        self.assertFalse(add_student("T001", "نام دیگر", "11-B", self.db_path))
        self.assertEqual(len(get_students(self.db_path)), 1)

    # 3. Incomplete student information
    def test_03_reject_incomplete_student_information(self):
        self.assertFalse(add_student("", "نام", "12-A", self.db_path))
        self.assertFalse(add_student("T002", " ", "12-A", self.db_path))
        self.assertFalse(add_student("T003", "نام", None, self.db_path))
        self.assertEqual(get_students(self.db_path), [])

    # 4. Retrieve student list
    def test_04_get_student_list(self):
        self.add_demo_student("T002")
        self.add_demo_student("T001")
        self.assertEqual([row[0] for row in get_students(self.db_path)],
                         ["T001", "T002"])

    # 5, 6, 7. Present, absent, and late records
    def test_05_06_07_save_present_absent_and_late(self):
        self.add_demo_student()
        for offset, status in enumerate(("present", "absent", "late"), start=17):
            self.assertTrue(save_attendance(
                self.record(day=f"2026-11-{offset}", status=status), self.db_path
            ))
        self.assertEqual(len(get_attendance_by_student("T001", self.db_path)), 3)

    # 8. Invalid status
    def test_08_reject_invalid_status(self):
        self.add_demo_student()
        self.assertFalse(save_attendance(
            self.record(status="excused"), self.db_path
        ))

    # 9. Invalid calendar date
    def test_09_reject_invalid_date(self):
        self.add_demo_student()
        for invalid in ("2026-02-30", "17-11-2026", "not-a-date", "2026-1-01"):
            self.assertFalse(save_attendance(
                self.record(day=invalid), self.db_path
            ))
        self.assertEqual(get_attendance_by_date("not-a-date", self.db_path), [])

    # 10. One attendance record per student per day
    def test_10_reject_duplicate_attendance_on_same_day(self):
        self.add_demo_student()
        self.assertTrue(save_attendance(self.record(), self.db_path))
        self.assertFalse(save_attendance(
            self.record(status="late"), self.db_path
        ))

    # 11. Attendance for a non-existent student
    def test_11_reject_attendance_for_unknown_student(self):
        self.assertFalse(save_attendance(
            self.record(student_id="MISSING"), self.db_path
        ))

    # 12. Daily report
    def test_12_get_daily_report(self):
        self.add_demo_student("T001")
        self.add_demo_student("T002")
        self.assertTrue(save_attendance(self.record("T001"), self.db_path))
        self.assertTrue(save_attendance(
            self.record("T002", status="absent"), self.db_path
        ))
        rows = get_attendance_by_date("2026-11-17", self.db_path)
        self.assertEqual(len(rows), 2)
        self.assertEqual({row[4] for row in rows}, {"present", "absent"})

    # 13. One student's attendance history
    def test_13_get_student_history(self):
        self.add_demo_student()
        self.assertTrue(save_attendance(self.record(day="2026-11-16"), self.db_path))
        self.assertTrue(save_attendance(
            self.record(day="2026-11-17", status="late"), self.db_path
        ))
        self.assertEqual(
            get_attendance_by_student("T001", self.db_path),
            [("2026-11-17", "late", "manual"),
             ("2026-11-16", "present", "manual")]
        )

    # 14. Daily statistics
    def test_14_daily_statistics(self):
        for sid in ("T001", "T002", "T003"):
            self.add_demo_student(sid)
        for sid, status in (("T001", "present"), ("T002", "absent"),
                            ("T003", "late")):
            self.assertTrue(save_attendance(
                self.record(sid, status=status), self.db_path
            ))
        self.assertEqual(
            get_daily_summary("2026-11-17", self.db_path),
            {"present": 1, "absent": 1, "late": 1, "total": 3}
        )

    def test_reject_invalid_source(self):
        self.add_demo_student()
        self.assertFalse(save_attendance(
            self.record(source="unknown"), self.db_path
        ))


if __name__ == "__main__":
    unittest.main(verbosity=2)
