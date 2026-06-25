from database.db import DatabaseManager

class StudentController:
    def __init__(self, view):
        self.view = view
        self.db = DatabaseManager()

    def load_students(self):
        students = self.db.get_all_students()
        self.view.set_students(students)

    def search(self, keyword):
        if not keyword.strip():
            self.load_students()
        else:
            results = self.db.search_students(keyword)
            self.view.set_students(results)

    def add_student(self, name, uni_id, notes):
        if not name or not uni_id:
            raise ValueError("الاسم والرقم الجامعي مطلوبان")
        self.db.add_student(name, uni_id, notes)
        self.load_students()

    def update_student(self, student_id, name, uni_id, notes):
        if not name or not uni_id:
            raise ValueError("الاسم والرقم الجامعي مطلوبان")
        self.db.update_student(student_id, name, uni_id, notes)
        self.load_students()

    def delete_student(self, student_id):
        self.db.delete_student(student_id)
        self.load_students()