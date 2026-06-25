import sqlite3
from contextlib import contextmanager

DB_NAME = "attendance.db"

class DatabaseManager:
    """مدير قاعدة البيانات SQLite - تنفيذ نمط Singleton"""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.conn = sqlite3.connect(DB_NAME, check_same_thread=False)
            cls._instance.conn.execute("PRAGMA foreign_keys = ON")
            cls._instance._create_tables()
        return cls._instance

    def _create_tables(self):
        cursor = self.conn.cursor()
        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                university_id TEXT UNIQUE NOT NULL,
                notes TEXT
            );

            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            );

            CREATE TABLE IF NOT EXISTS student_subject (
                student_id INTEGER,
                subject_id INTEGER,
                PRIMARY KEY (student_id, subject_id),
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                subject_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('حضور','غياب','تأخير')),
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE,
                UNIQUE(student_id, subject_id, date)
            );
        """)
        self.conn.commit()

    @contextmanager
    def transaction(self):
        """مدير سياق للمعاملات"""
        try:
            yield self.conn
            self.conn.commit()
        except Exception as e:
            self.conn.rollback()
            raise e

    # ========== الطلاب ==========
    def get_all_students(self):
        cur = self.conn.execute("SELECT id, name, university_id, notes FROM students ORDER BY name")
        return cur.fetchall()

    def search_students(self, keyword):
        query = """SELECT id, name, university_id, notes FROM students
                   WHERE name LIKE ? OR university_id LIKE ?
                   ORDER BY name"""
        cur = self.conn.execute(query, (f"%{keyword}%", f"%{keyword}%"))
        return cur.fetchall()

    def add_student(self, name, university_id, notes):
        try:
            with self.transaction() as conn:
                conn.execute("INSERT INTO students (name, university_id, notes) VALUES (?,?,?)",
                             (name, university_id, notes))
        except sqlite3.IntegrityError:
            raise ValueError("الرقم الجامعي موجود مسبقاً")

    def update_student(self, student_id, name, university_id, notes):
        try:
            with self.transaction() as conn:
                conn.execute("UPDATE students SET name=?, university_id=?, notes=? WHERE id=?",
                             (name, university_id, notes, student_id))
        except sqlite3.IntegrityError:
            raise ValueError("الرقم الجامعي موجود مسبقاً")

    def delete_student(self, student_id):
        with self.transaction() as conn:
            conn.execute("DELETE FROM students WHERE id=?", (student_id,))

    # ========== المواد ==========
    def get_all_subjects(self):
        cur = self.conn.execute("SELECT id, name FROM subjects ORDER BY name")
        return cur.fetchall()

    def add_subject(self, name):
        try:
            with self.transaction() as conn:
                conn.execute("INSERT INTO subjects (name) VALUES (?)", (name,))
        except sqlite3.IntegrityError:
            raise ValueError("المادة موجودة مسبقاً")

    def update_subject(self, subject_id, name):
        try:
            with self.transaction() as conn:
                conn.execute("UPDATE subjects SET name=? WHERE id=?", (name, subject_id))
        except sqlite3.IntegrityError:
            raise ValueError("اسم المادة موجود مسبقاً")

    def delete_subject(self, subject_id):
        with self.transaction() as conn:
            conn.execute("DELETE FROM subjects WHERE id=?", (subject_id,))

    # ========== تسجيل الطلاب في المواد ==========
    def get_enrolled_students(self, subject_id):
        query = """SELECT s.id, s.name, s.university_id
                   FROM students s
                   INNER JOIN student_subject ss ON s.id = ss.student_id
                   WHERE ss.subject_id = ?
                   ORDER BY s.name"""
        cur = self.conn.execute(query, (subject_id,))
        return cur.fetchall()

    def get_not_enrolled_students(self, subject_id):
        query = """SELECT s.id, s.name, s.university_id FROM students s
                   WHERE s.id NOT IN (
                       SELECT student_id FROM student_subject WHERE subject_id = ?
                   )
                   ORDER BY s.name"""
        cur = self.conn.execute(query, (subject_id,))
        return cur.fetchall()

    def enroll_student(self, student_id, subject_id):
        try:
            with self.transaction() as conn:
                conn.execute("INSERT OR IGNORE INTO student_subject (student_id, subject_id) VALUES (?,?)",
                             (student_id, subject_id))
        except Exception:
            pass  # سجل موجود مسبقاً

    def unenroll_student(self, student_id, subject_id):
        with self.transaction() as conn:
            conn.execute("DELETE FROM student_subject WHERE student_id=? AND subject_id=?",
                         (student_id, subject_id))

    # ========== الحضور ==========
    def record_attendance(self, student_id, subject_id, date, status):
        with self.transaction() as conn:
            conn.execute("""INSERT OR REPLACE INTO attendance (student_id, subject_id, date, status)
                            VALUES (?, ?, ?, ?)""",
                         (student_id, subject_id, date, status))

    def get_attendance_for_date(self, subject_id, date):
        query = """SELECT a.student_id, a.status
                   FROM attendance a
                   WHERE a.subject_id = ? AND a.date = ?"""
        cur = self.conn.execute(query, (subject_id, date))
        return {row[0]: row[1] for row in cur.fetchall()}

    def get_attendance_records(self, student_id=None, subject_id=None, date_from=None, date_to=None):
        conditions = []
        params = []
        if student_id is not None:
            conditions.append("a.student_id = ?")
            params.append(student_id)
        if subject_id is not None:
            conditions.append("a.subject_id = ?")
            params.append(subject_id)
        if date_from:
            conditions.append("a.date >= ?")
            params.append(date_from)
        if date_to:
            conditions.append("a.date <= ?")
            params.append(date_to)

        where = " AND ".join(conditions) if conditions else "1=1"
        query = f"""SELECT s.name AS student_name, sub.name AS subject_name, a.date, a.status
                    FROM attendance a
                    JOIN students s ON a.student_id = s.id
                    JOIN subjects sub ON a.subject_id = sub.id
                    WHERE {where}
                    ORDER BY a.date DESC, s.name"""
        cur = self.conn.execute(query, params)
        return cur.fetchall()

    def get_attendance_percentage(self, student_id=None):
        """نسبة الحضور لكل طالب (أو لطالب محدد)"""
        if student_id:
            query = """SELECT s.name,
                              SUM(CASE WHEN a.status = 'حضور' THEN 1 ELSE 0 END) AS attended,
                              COUNT(a.id) AS total
                       FROM students s
                       LEFT JOIN attendance a ON s.id = a.student_id
                       WHERE s.id = ?
                       GROUP BY s.id"""
            cur = self.conn.execute(query, (student_id,))
        else:
            query = """SELECT s.name,
                              SUM(CASE WHEN a.status = 'حضور' THEN 1 ELSE 0 END) AS attended,
                              COUNT(a.id) AS total
                       FROM students s
                       LEFT JOIN attendance a ON s.id = a.student_id
                       GROUP BY s.id
                       ORDER BY s.name"""
            cur = self.conn.execute(query)
        return cur.fetchall()

    def get_absent_students(self, date_from=None, date_to=None):
        conditions = ["a.status = 'غياب'"]
        params = []
        if date_from:
            conditions.append("a.date >= ?")
            params.append(date_from)
        if date_to:
            conditions.append("a.date <= ?")
            params.append(date_to)
        where = " AND ".join(conditions)
        query = f"""SELECT s.name, COUNT(*) AS cnt
                    FROM attendance a
                    JOIN students s ON a.student_id = s.id
                    WHERE {where}
                    GROUP BY s.id
                    ORDER BY cnt DESC, s.name"""
        cur = self.conn.execute(query, params)
        return cur.fetchall()