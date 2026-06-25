import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from ui.main_window import MainWindow
from database.db import DatabaseManager

def main():
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)  # واجهة عربية

    # تعيين خط افتراضي مناسب للقراءة
    font = QFont()
    font.setPointSize(10)
    app.setFont(font)

    # تهيئة قاعدة البيانات (إنشاء الجداول عند أول استدعاء)
    DatabaseManager()

    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()