from PySide6.QtWidgets import (QMainWindow, QTabWidget, QVBoxLayout, QWidget,
                               QApplication, QLabel, QStatusBar)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QKeySequence, QShortcut
from ui.student_widget import StudentWidget
from ui.subject_widget import SubjectWidget
from ui.attendance_widget import AttendanceWidget
from ui.report_widget import ReportWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("نظام إدارة الحضور والغياب")
        self.resize(1000, 700)
        self.setLayoutDirection(Qt.RightToLeft)  # دعم العربية

        # ---- إعدادات التكبير ----
        self.font_factor = 100               # النسبة المئوية (100% = افتراضي)
        self.base_font = QFont(QApplication.font())  # نحفظ الخط الأساسي

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        self.student_tab = StudentWidget()
        self.subject_tab = SubjectWidget()
        self.attendance_tab = AttendanceWidget()
        self.report_tab = ReportWidget()

        self.tabs.addTab(self.student_tab, "الطلاب")
        self.tabs.addTab(self.subject_tab, "المواد")
        self.tabs.addTab(self.attendance_tab, "تسجيل الحضور")
        self.tabs.addTab(self.report_tab, "التقارير")

        # ربط مؤقت لتحديث القوائم المنسدلة عند التبديل
        self.tabs.currentChanged.connect(self._on_tab_changed)

        # ---- اختصارات لوحة المفاتيح للتكبير والتصغير ----
        QShortcut(QKeySequence("Ctrl+="), self, self.zoom_in)    # Ctrl + =
        QShortcut(QKeySequence("Ctrl+-"), self, self.zoom_out)   # Ctrl + -
        # أيضاً دعم Ctrl+Shift+= (لأن بعض اللوحات + يكون مع Shift)
        QShortcut(QKeySequence("Ctrl+Shift+="), self, self.zoom_in)

        # ---- عرض نسبة التكبير في شريط الحالة ----
        self.status_label = QLabel("100%")
        self.statusBar().addPermanentWidget(self.status_label)

        # تطبيق الخط المبدئي
        self.apply_font_scale()

    # ========== دوال التكبير والتصغير ==========
    def apply_font_scale(self):
        """تطبيق حجم الخط الحالي على كل عناصر الواجهة"""
        new_font = QFont(self.base_font)
        # حساب الحجم الجديد بناءً على النسبة
        new_size = self.base_font.pointSizeF() * self.font_factor / 100.0
        new_font.setPointSizeF(new_size)

        # تعيين الخط العام للتطبيق (يؤثر على العناصر الجديدة)
        QApplication.setFont(new_font)

        # تحديث جميع العناصر الموجودة حالياً في النافذة الرئيسية
        for widget in self.findChildren(QWidget):
            widget.setFont(new_font)
            # إذا كان جدولاً، نعدل حجم الأعمدة والصفوف ليتناسب مع الخط الجديد
            from PySide6.QtWidgets import QTableWidget
            if isinstance(widget, QTableWidget):
                widget.resizeColumnsToContents()
                widget.resizeRowsToContents()

    def zoom_in(self):
        """تكبير الخط (بحد أقصى 200%)"""
        if self.font_factor < 200:
            self.font_factor += 10
            self.apply_font_scale()
            self.status_label.setText(f"{self.font_factor}%")

    def zoom_out(self):
        """تصغير الخط (بحد أدنى 50%)"""
        if self.font_factor > 50:
            self.font_factor -= 10
            self.apply_font_scale()
            self.status_label.setText(f"{self.font_factor}%")

    def _on_tab_changed(self, index):
        if index == 2:   # تبويب الحضور
            self.attendance_tab.refresh_subjects()
        elif index == 3: # التقارير
            self.report_tab.refresh_filters()