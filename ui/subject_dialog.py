from PySide6.QtWidgets import QDialog, QFormLayout, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox
from PySide6.QtCore import Qt

class SubjectDialog(QDialog):
    def __init__(self, parent=None, name=""):
        super().__init__(parent)
        self.setWindowTitle("بيانات المادة")
        self.setLayoutDirection(Qt.RightToLeft)

        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.name_edit = QLineEdit(name)
        self.name_edit.setPlaceholderText("اسم المادة")
        form.addRow("الاسم:", self.name_edit)
        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(QPushButton("حفظ", clicked=self._on_save))
        btn_layout.addWidget(QPushButton("إلغاء", clicked=self.reject))
        layout.addLayout(btn_layout)

    def _on_save(self):
        self.name = self.name_edit.text().strip()
        if not self.name:
            QMessageBox.warning(self, "تنبيه", "اسم المادة مطلوب")
            return
        self.accept()