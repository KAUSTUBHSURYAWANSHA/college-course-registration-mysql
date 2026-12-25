"""Beginner-friendly College Course Registration System (Flask + MySQL)."""

import os
from pathlib import Path

import mysql.connector
from flask import Flask, flash, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "course-registration-demo-key")


class Database:
    """Small wrapper that gives MySQL cursors a convenient execute interface."""

    def __init__(self):
        self.connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "college_registration"),
        )

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is None:
            self.connection.commit()
        else:
            self.connection.rollback()
        self.connection.close()

    def execute(self, sql, params=()):
        cursor = self.connection.cursor(dictionary=True)
        cursor.execute(sql, params)
        return cursor


def connect_db():
    return Database()


def init_db():
    with connect_db() as db:
        schema = (BASE_DIR / "schema.sql").read_text(encoding="utf-8")
        for statement in schema.split(";"):
            if statement.strip():
                db.execute(statement)
        # Add a few sample courses the first time the app starts.
        sample_courses = (
            ("CS101", "Introduction to Programming", "Dr. Rao", 3, 30),
            ("DB201", "Database Systems", "Prof. Shah", 4, 25),
            ("MA110", "College Mathematics", "Dr. Iyer", 3, 35),
        )
        for course in sample_courses:
            db.execute("""INSERT IGNORE INTO courses
                (course_code, course_name, instructor, credits, capacity)
                VALUES (%s, %s, %s, %s, %s)""", course)


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("student_name", "").strip()
        email = request.form.get("student_email", "").strip()
        course_id = request.form.get("course_id", "").strip()
        if not name or not email or not course_id:
            flash("Please enter your name and email, then choose a course.", "error")
            return redirect(url_for("index"))
        try:
            with connect_db() as db:
                course = db.execute("""SELECT c.*,
                    (SELECT COUNT(*) FROM registrations r WHERE r.course_id=c.course_id) AS enrolled
                    FROM courses c WHERE c.course_id=%s""", (course_id,)).fetchone()
                if course is None:
                    flash("That course could not be found.", "error")
                elif course["enrolled"] >= course["capacity"]:
                    flash("This course is full.", "error")
                else:
                    student = db.execute("SELECT student_id FROM students WHERE email=%s", (email,)).fetchone()
                    if student:
                        student_id = student["student_id"]
                        db.execute("UPDATE students SET full_name=%s WHERE student_id=%s", (name, student_id))
                    else:
                        student_id = db.execute(
                            "INSERT INTO students (full_name, email) VALUES (%s, %s)", (name, email)
                        ).lastrowid
                    db.execute("INSERT INTO registrations (student_id, course_id) VALUES (%s, %s)",
                               (student_id, course_id))
                    flash(f"Registered for {course['course_code']} — {course['course_name']}.", "success")
        except mysql.connector.IntegrityError:
            flash("You are already registered for that course.", "error")
        return redirect(url_for("index"))

    with connect_db() as db:
        courses = db.execute("""SELECT c.*,
            (SELECT COUNT(*) FROM registrations r WHERE r.course_id=c.course_id) AS enrolled
            FROM courses c ORDER BY c.course_code""").fetchall()
        registrations = db.execute("""SELECT r.registration_id, s.full_name, s.email,
            c.course_code, c.course_name FROM registrations r
            JOIN students s ON r.student_id=s.student_id
            JOIN courses c ON r.course_id=c.course_id
            ORDER BY r.registered_at DESC""").fetchall()
    return render_template("index.html", courses=courses, registrations=registrations)


@app.post("/drop/<int:registration_id>")
def drop_course(registration_id):
    with connect_db() as db:
        db.execute("DELETE FROM registrations WHERE registration_id=%s", (registration_id,))
    flash("Registration removed.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
