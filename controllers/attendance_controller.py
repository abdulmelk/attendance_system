from database.db import DatabaseManager
from PySide6.QtCore import QDate

class AttendanceController:
    def __init__(self, view):
        self.view = view
        self.db = DatabaseManager()

    def load_subjects(self):
        return self.db.get_all_subjects()

    def get_enrolled_students(self, subject_id):
        return self.db.get_enrolled_students(subject_id)

    def get_current_attendance(self, subject_id, date_str):
        return self.db.get_attendance_for_date(subject_id, date_str)

    def record_attendance(self, student_id, subject_id, date_str, status):
        self.db.record_attendance(student_id, subject_id, date_str, status)

    def bulk_record_present(self, subject_id, date_str, student_ids):
        for sid in student_ids:
            try:
                self.db.record_attendance(sid, subject_id, date_str, "حضور")
            except:
                pass