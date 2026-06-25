from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QComboBox, QDateEdit, QPushButton, QTableWidget,
                               QTableWidgetItem, QHeaderView, QMessageBox, QFileDialog)
from PySide6.QtCore import Qt, QDate
from controllers.report_controller import ReportController
import csv

class ReportWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.controller = ReportController(self)
        self._init_ui()
        self.refresh_filters()

    def _init_ui(self):
        layout = QVBoxLayout(self)

        # عوامل التصفية
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("الطالب:"))
        self.student_combo = QComboBox()
        self.student_combo.addItem("الكل", None)
        filter_layout.addWidget(self.student_combo)

        filter_layout.addWidget(QLabel("المادة:"))
        self.subject_combo = QComboBox()
        self.subject_combo.addItem("الكل", None)
        filter_layout.addWidget(self.subject_combo)

        filter_layout.addWidget(QLabel("من تاريخ:"))
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(QDate.currentDate().addMonths(-1))
        filter_layout.addWidget(self.date_from)

        filter_layout.addWidget(QLabel("إلى تاريخ:"))
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(QDate.currentDate())
        filter_layout.addWidget(self.date_to)

        layout.addLayout(filter_layout)

        # أزرار الأوامر
        btn_layout = QHBoxLayout()
        self.btn_show_records = QPushButton("عرض سجلات الحضور")
        self.btn_show_records.clicked.connect(self.show_records)
        btn_layout.addWidget(self.btn_show_records)

        self.btn_percentage = QPushButton("حساب نسبة الحضور")
        self.btn_percentage.clicked.connect(self.show_percentages)
        btn_layout.addWidget(self.btn_percentage)

        self.btn_absents = QPushButton("عرض الطلاب المتغيبين")
        self.btn_absents.clicked.connect(self.show_absents)
        btn_layout.addWidget(self.btn_absents)

        self.btn_export = QPushButton("تصدير إلى CSV")
        self.btn_export.clicked.connect(self.export_csv)
        btn_layout.addWidget(self.btn_export)

        layout.addLayout(btn_layout)

        # جدول النتائج
        self.table = QTableWidget()
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)

    def refresh_filters(self):
        students, subjects = self.controller.load_filters()
        # تحديث الطلاب
        self.student_combo.clear()
        self.student_combo.addItem("الكل", None)
        for sid, name, *_ in students:
            self.student_combo.addItem(name, sid)
        # تحديث المواد
        self.subject_combo.clear()
        self.subject_combo.addItem("الكل", None)
        for sid, name in subjects:
            self.subject_combo.addItem(name, sid)

    def _get_filter_values(self):
        student_id = self.student_combo.currentData()
        subject_id = self.subject_combo.currentData()
        date_f = self.date_from.date().toString("yyyy-MM-dd")
        date_t = self.date_to.date().toString("yyyy-MM-dd")
        return student_id, subject_id, date_f, date_t

    def show_records(self):
        sid, sub_id, dfrom, dto = self._get_filter_values()
        records = self.controller.get_records(sid, sub_id, dfrom, dto)
        self.table.clear()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["الطالب", "المادة", "التاريخ", "الحالة"])
        self.table.setRowCount(len(records))
        for i, row in enumerate(records):
            for j, val in enumerate(row):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(i, j, item)

    def show_percentages(self):
        sid, _, _, _ = self._get_filter_values()
        data = self.controller.get_percentages(sid)
        self.table.clear()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["الطالب", "عدد الحضور", "إجمالي التسجيلات", "النسبة المئوية"])
        self.table.setRowCount(len(data))
        for i, row in enumerate(data):
            name, attended, total = row
            percent = f"{(attended / total * 100):.1f}%" if total > 0 else "0%"
            for j, val in enumerate([name, str(attended), str(total), percent]):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(i, j, item)

    def show_absents(self):
        _, _, dfrom, dto = self._get_filter_values()
        data = self.controller.get_absents(dfrom, dto)
        self.table.clear()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["الطالب", "عدد مرات الغياب"])
        self.table.setRowCount(len(data))
        for i, (name, cnt) in enumerate(data):
            self.table.setItem(i, 0, QTableWidgetItem(name))
            item = QTableWidgetItem(str(cnt))
            item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 1, item)

    def export_csv(self):
        if self.table.rowCount() == 0:
            QMessageBox.information(self, "معلومة", "لا توجد بيانات للتصدير")
            return
        path, _ = QFileDialog.getSaveFileName(self, "حفظ التقرير", "", "CSV Files (*.csv)")
        if not path:
            return
        try:
            with open(path, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)
                headers = [self.table.horizontalHeaderItem(j).text() for j in range(self.table.columnCount())]
                writer.writerow(headers)
                for row in range(self.table.rowCount()):
                    row_data = []
                    for col in range(self.table.columnCount()):
                        item = self.table.item(row, col)
                        row_data.append(item.text() if item else "")
                    writer.writerow(row_data)
            QMessageBox.information(self, "تم", "تم تصدير الملف بنجاح")
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"فشل التصدير: {e}")