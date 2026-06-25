from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                               QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView,
                               QMessageBox)
from PySide6.QtCore import Qt, Signal
from controllers.student_controller import StudentController
from ui.student_dialog import StudentDialog

class StudentWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.controller = StudentController(self)
        self._init_ui()
        self.controller.load_students()

    def _init_ui(self):
        layout = QVBoxLayout(self)

        # شريط الأدوات
        toolbar = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("بحث بالاسم أو الرقم الجامعي...")
        self.search_edit.textChanged.connect(self._on_search)
        toolbar.addWidget(self.search_edit)

        self.btn_add = QPushButton("إضافة طالب")
        self.btn_add.clicked.connect(self._on_add)
        toolbar.addWidget(self.btn_add)

        self.btn_edit = QPushButton("تعديل")
        self.btn_edit.clicked.connect(self._on_edit)
        toolbar.addWidget(self.btn_edit)

        self.btn_delete = QPushButton("حذف")
        self.btn_delete.clicked.connect(self._on_delete)
        toolbar.addWidget(self.btn_delete)

        layout.addLayout(toolbar)

        # جدول الطلاب
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["المعرف", "الاسم", "الرقم الجامعي", "ملاحظات"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        # إخفاء عمود المعرف
        self.table.setColumnHidden(0, True)
        layout.addWidget(self.table)

    def set_students(self, students):
        self.table.setRowCount(0)
        for row_data in students:
            row = self.table.rowCount()
            self.table.insertRow(row)
            for col, value in enumerate(row_data):
                item = QTableWidgetItem(str(value) if value else "")
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, col, item)

    def _on_search(self, text):
        self.controller.search(text)

    def _on_add(self):
        dialog = StudentDialog(self)
        if dialog.exec():
            try:
                self.controller.add_student(dialog.name, dialog.uni_id, dialog.notes)
            except Exception as e:
                QMessageBox.critical(self, "خطأ", str(e))

    def _on_edit(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "تنبيه", "اختر طالباً للتعديل")
            return
        student_id = int(self.table.item(row, 0).text())
        name = self.table.item(row, 1).text()
        uni_id = self.table.item(row, 2).text()
        notes = self.table.item(row, 3).text()
        dialog = StudentDialog(self, name, uni_id, notes)
        if dialog.exec():
            try:
                self.controller.update_student(student_id, dialog.name, dialog.uni_id, dialog.notes)
            except Exception as e:
                QMessageBox.critical(self, "خطأ", str(e))

    def _on_delete(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "تنبيه", "اختر طالباً للحذف")
            return
        student_id = int(self.table.item(row, 0).text())
        name = self.table.item(row, 1).text()
        reply = QMessageBox.question(self, "تأكيد الحذف",
                                     f"هل أنت متأكد من حذف الطالب '{name}'؟",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.controller.delete_student(student_id)
            QMessageBox.information(self, "تم", "تم الحذف بنجاح")