from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                               QTableWidget, QTableWidgetItem, QHeaderView,
                               QMessageBox)
from PySide6.QtCore import Qt
from controllers.subject_controller import SubjectController
from ui.subject_dialog import SubjectDialog
from ui.enrollment_dialog import EnrollmentDialog

class SubjectWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.controller = SubjectController(self)
        self._init_ui()
        self.controller.load_subjects()

    def _init_ui(self):
        layout = QVBoxLayout(self)

        toolbar = QHBoxLayout()
        self.btn_add = QPushButton("إضافة مادة")
        self.btn_add.clicked.connect(self._on_add)
        toolbar.addWidget(self.btn_add)

        self.btn_edit = QPushButton("تعديل اسم المادة")
        self.btn_edit.clicked.connect(self._on_edit)
        toolbar.addWidget(self.btn_edit)

        self.btn_delete = QPushButton("حذف مادة")
        self.btn_delete.clicked.connect(self._on_delete)
        toolbar.addWidget(self.btn_delete)

        self.btn_enroll = QPushButton("إدارة طلاب المادة")
        self.btn_enroll.clicked.connect(self._on_manage_enrollment)
        toolbar.addWidget(self.btn_enroll)

        layout.addLayout(toolbar)

        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["المعرف", "اسم المادة"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setColumnHidden(0, True)
        layout.addWidget(self.table)

    def set_subjects(self, subjects):
        self.table.setRowCount(0)
        for row_data in subjects:
            row = self.table.rowCount()
            self.table.insertRow(row)
            for col, value in enumerate(row_data):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, col, item)

    def _get_selected_subject_id(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "تنبيه", "اختر مادة أولاً")
            return None
        return int(self.table.item(row, 0).text())

    def _on_add(self):
        dialog = SubjectDialog(self)
        if dialog.exec():
            try:
                self.controller.add_subject(dialog.name)
            except Exception as e:
                QMessageBox.critical(self, "خطأ", str(e))

    def _on_edit(self):
        subject_id = self._get_selected_subject_id()
        if not subject_id:
            return
        old_name = self.table.item(self.table.currentRow(), 1).text()
        dialog = SubjectDialog(self, old_name)
        if dialog.exec():
            try:
                self.controller.update_subject(subject_id, dialog.name)
            except Exception as e:
                QMessageBox.critical(self, "خطأ", str(e))

    def _on_delete(self):
        subject_id = self._get_selected_subject_id()
        if not subject_id:
            return
        name = self.table.item(self.table.currentRow(), 1).text()
        reply = QMessageBox.question(self, "تأكيد الحذف",
                                     f"هل أنت متأكد من حذف مادة '{name}'؟",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.controller.delete_subject(subject_id)
            QMessageBox.information(self, "تم", "تم الحذف بنجاح")

    def _on_manage_enrollment(self):
        subject_id = self._get_selected_subject_id()
        if not subject_id:
            return
        enrolled = self.controller.get_enrolled_students(subject_id)
        not_enrolled = self.controller.get_not_enrolled_students(subject_id)
        dialog = EnrollmentDialog(subject_id, enrolled, not_enrolled, self)
        if dialog.exec():
            to_add, to_remove = dialog.get_changes()
            for sid in to_add:
                self.controller.enroll_student(sid, subject_id)
            for sid in to_remove:
                self.controller.unenroll_student(sid, subject_id)