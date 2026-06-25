from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QComboBox, QCalendarWidget, QPushButton,
                               QTableWidget, QTableWidgetItem, QHeaderView,
                               QMessageBox, QCheckBox)
from PySide6.QtCore import Qt, QDate
from controllers.attendance_controller import AttendanceController

class AttendanceWidget(QWidget):
    STATUS_COLORS = {
        "حضور": "#c8e6c9",
        "غياب": "#ffcdd2",
        "تأخير": "#fff9c4"
    }

    def __init__(self):
        super().__init__()
        self.controller = AttendanceController(self)
        self._init_ui()
        self.refresh_subjects()

    def _init_ui(self):
        layout = QVBoxLayout(self)

        # صف الاختيارات
        top_layout = QHBoxLayout()
        top_layout.addWidget(QLabel("المادة:"))
        self.subject_combo = QComboBox()
        self.subject_combo.currentIndexChanged.connect(self._on_subject_changed)
        top_layout.addWidget(self.subject_combo)

        top_layout.addWidget(QLabel("التاريخ:"))
        self.calendar = QCalendarWidget()
        self.calendar.setMaximumDate(QDate.currentDate())
        self.calendar.setGridVisible(True)
        self.calendar.setFixedSize(300, 200)
        self.calendar.clicked.connect(self._on_date_changed)
        top_layout.addWidget(self.calendar)

        top_layout.addStretch()
        layout.addLayout(top_layout)

        # أزرار التسجيل الجماعي
        bulk_layout = QHBoxLayout()
        self.check_all = QCheckBox("تحديد الكل")
        self.check_all.stateChanged.connect(self._on_select_all)
        bulk_layout.addWidget(self.check_all)

        self.btn_bulk_present = QPushButton("تسجيل حضور للجميع")
        self.btn_bulk_present.clicked.connect(self._bulk_present)
        bulk_layout.addWidget(self.btn_bulk_present)
        bulk_layout.addStretch()
        layout.addLayout(bulk_layout)

        # جدول الطلاب والحضور
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["المعرف", "الاسم", "الرقم الجامعي", "الحالة الحالية", ""])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setColumnHidden(0, True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)

    def refresh_subjects(self):
        self.subject_combo.clear()
        subjects = self.controller.load_subjects()
        for sub_id, sub_name in subjects:
            self.subject_combo.addItem(sub_name, sub_id)

    def _on_subject_changed(self):
        self._populate_students()

    def _on_date_changed(self):
        self._populate_students()

    def _get_selected_date(self):
        return self.calendar.selectedDate().toString("yyyy-MM-dd")

    def _get_selected_subject_id(self):
        return self.subject_combo.currentData()

    def _populate_students(self):
        subject_id = self._get_selected_subject_id()
        if subject_id is None:
            self.table.setRowCount(0)
            return
        students = self.controller.get_enrolled_students(subject_id)
        date_str = self._get_selected_date()
        status_dict = self.controller.get_current_attendance(subject_id, date_str)

        self.table.setRowCount(0)
        for sid, name, uni_id in students:
            row = self.table.rowCount()
            self.table.insertRow(row)

            # المعرف
            self.table.setItem(row, 0, QTableWidgetItem(str(sid)))
            self.table.item(row, 0).setTextAlignment(Qt.AlignCenter)

            # الاسم
            name_item = QTableWidgetItem(name)
            name_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 1, name_item)

            # الرقم الجامعي
            uni_item = QTableWidgetItem(uni_id)
            uni_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 2, uni_item)

            # الحالة الحالية
            current_status = status_dict.get(sid, "")
            status_item = QTableWidgetItem(current_status)
            status_item.setTextAlignment(Qt.AlignCenter)
            if current_status in self.STATUS_COLORS:
                status_item.setBackground(self.STATUS_COLORS[current_status])
            self.table.setItem(row, 3, status_item)

            # أزرار الحالة
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(2, 2, 2, 2)
            btn_layout.setSpacing(2)

            for status_text, label in [("حضور", "ح"), ("غياب", "غ"), ("تأخير", "ت")]:
                btn = QPushButton(label)
                btn.setFixedSize(28, 28)
                btn.setToolTip(status_text)
                btn.clicked.connect(lambda checked, s=sid, st=status_text: self._record(s, st))
                btn_layout.addWidget(btn)

            self.table.setCellWidget(row, 4, btn_widget)

    def _record(self, student_id, status):
        subject_id = self._get_selected_subject_id()
        date_str = self._get_selected_date()
        if subject_id is None:
            return
        self.controller.record_attendance(student_id, subject_id, date_str, status)
        # تحديث الصف فقط
        self._update_row_status(student_id, status)

    def _update_row_status(self, student_id, status):
        for row in range(self.table.rowCount()):
            if int(self.table.item(row, 0).text()) == student_id:
                status_item = QTableWidgetItem(status)
                status_item.setTextAlignment(Qt.AlignCenter)
                if status in self.STATUS_COLORS:
                    status_item.setBackground(self.STATUS_COLORS[status])
                self.table.setItem(row, 3, status_item)
                break

    def _on_select_all(self, state):
        # لا يؤثر على الجدول حالياً، يُستخدم مع bulk
        pass

    def _bulk_present(self):
        subject_id = self._get_selected_subject_id()
        if subject_id is None:
            return
        reply = QMessageBox.question(self, "تأكيد", "سيتم تسجيل حضور لجميع الطلاب في هذا التاريخ. متابعة؟",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return
        date_str = self._get_selected_date()
        student_ids = []
        for row in range(self.table.rowCount()):
            sid = int(self.table.item(row, 0).text())
            student_ids.append(sid)
        self.controller.bulk_record_present(subject_id, date_str, student_ids)
        self._populate_students()  # تحديث كامل