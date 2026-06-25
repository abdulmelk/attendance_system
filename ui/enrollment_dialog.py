from PySide6.QtWidgets import (QDialog, QVBoxLayout, QListWidget, QListWidgetItem,
                               QPushButton, QHBoxLayout, QLabel, QCheckBox)
from PySide6.QtCore import Qt

class EnrollmentDialog(QDialog):
    def __init__(self, subject_id, enrolled, not_enrolled, parent=None):
        super().__init__(parent)
        self.subject_id = subject_id
        self.enrolled_ids = {s[0]: True for s in enrolled}
        self.not_enrolled_data = not_enrolled
        self.setWindowTitle("إدارة تسجيل الطلاب في المادة")
        self.resize(500, 400)
        self.setLayoutDirection(Qt.RightToLeft)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("اختر الطلاب المسجلين:"))
        self.list_widget = QListWidget()
        self.checkboxes = {}  # student_id -> QCheckBox

        # إضافة جميع الطلاب مع مربعات اختيار
        all_students = [(s[0], s[1], s[2], True) for s in enrolled] + \
                       [(s[0], s[1], s[2], False) for s in not_enrolled]
        all_students.sort(key=lambda x: x[1])  # ترتيب بالاسم

        for sid, name, uni_id, is_enrolled in all_students:
            item = QListWidgetItem()
            cb = QCheckBox(f"{name} ({uni_id})")
            cb.setChecked(is_enrolled)
            self.checkboxes[sid] = cb
            self.list_widget.addItem(item)
            self.list_widget.setItemWidget(item, cb)

        layout.addWidget(self.list_widget)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(QPushButton("حفظ التغييرات", clicked=self.accept))
        btn_layout.addWidget(QPushButton("إلغاء", clicked=self.reject))
        layout.addLayout(btn_layout)

        self.initial_enrolled = set(self.enrolled_ids.keys())

    def get_changes(self):
        """يعيد (to_add, to_remove) بناءً على الوضع الحالي"""
        current_enrolled = set(sid for sid, cb in self.checkboxes.items() if cb.isChecked())
        to_add = current_enrolled - self.initial_enrolled
        to_remove = self.initial_enrolled - current_enrolled
        return list(to_add), list(to_remove)