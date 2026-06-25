from PySide6.QtWidgets import (QDialog, QFormLayout, QLineEdit, QTextEdit,
                               QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox)
from PySide6.QtCore import Qt

class StudentDialog(QDialog):
    def __init__(self, parent=None, name="", uni_id="", notes=""):
        super().__init__(parent)
        self.setWindowTitle("بيانات الطالب")
        self.resize(400, 300)
        self.setLayoutDirection(Qt.RightToLeft)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.name_edit = QLineEdit(name)
        self.name_edit.setPlaceholderText("الاسم الكامل")
        form.addRow("الاسم:", self.name_edit)

        self.uni_id_edit = QLineEdit(uni_id)
        self.uni_id_edit.setPlaceholderText("الرقم الجامعي")
        form.addRow("الرقم الجامعي:", self.uni_id_edit)

        self.notes_edit = QTextEdit()
        self.notes_edit.setPlainText(notes)
        self.notes_edit.setPlaceholderText("ملاحظات إضافية")
        form.addRow("ملاحظات:", self.notes_edit)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        self.btn_save = QPushButton("حفظ")
        self.btn_save.clicked.connect(self._on_save)
        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(QPushButton("إلغاء", clicked=self.reject))
        layout.addLayout(btn_layout)

    def _on_save(self):
        self.name = self.name_edit.text().strip()
        self.uni_id = self.uni_id_edit.text().strip()
        self.notes = self.notes_edit.toPlainText().strip()
        if not self.name or not self.uni_id:
            QMessageBox.warning(self, "تنبيه", "الاسم والرقم الجامعي مطلوبان")
            return
        self.accept()