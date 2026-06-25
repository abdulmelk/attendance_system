from database.db import DatabaseManager

class SubjectController:
    def __init__(self, view):
        self.view = view
        self.db = DatabaseManager()

    def load_subjects(self):
        subjects = self.db.get_all_subjects()
        self.view.set_subjects(subjects)

    def add_subject(self, name):
        if not name.strip():
            raise ValueError("اسم المادة مطلوب")
        self.db.add_subject(name)
        self.load_subjects()

    def update_subject(self, subject_id, name):
        if not name.strip():
            raise ValueError("اسم المادة مطلوب")
        self.db.update_subject(subject_id, name)
        self.load_subjects()

    def delete_subject(self, subject_id):
        self.db.delete_subject(subject_id)
        self.load_subjects()

    def get_enrolled_students(self, subject_id):
        return self.db.get_enrolled_students(subject_id)

    def get_not_enrolled_students(self, subject_id):
        return self.db.get_not_enrolled_students(subject_id)

    def enroll_student(self, student_id, subject_id):
        self.db.enroll_student(student_id, subject_id)

    def unenroll_student(self, student_id, subject_id):
        self.db.unenroll_student(student_id, subject_id)