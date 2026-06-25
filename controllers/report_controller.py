from database.db import DatabaseManager

class ReportController:
    def __init__(self, view):
        self.view = view
        self.db = DatabaseManager()

    def load_filters(self):
        students = self.db.get_all_students()
        subjects = self.db.get_all_subjects()
        return students, subjects

    def get_records(self, student_id, subject_id, date_from, date_to):
        return self.db.get_attendance_records(student_id, subject_id, date_from, date_to)

    def get_percentages(self, student_id=None):
        return self.db.get_attendance_percentage(student_id)

    def get_absents(self, date_from, date_to):
        return self.db.get_absent_students(date_from, date_to)