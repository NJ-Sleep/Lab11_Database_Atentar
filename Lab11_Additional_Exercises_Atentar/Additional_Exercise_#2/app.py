from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

# DATABASE SETUP
def init_db():
    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_name TEXT NOT NULL,
        date TEXT NOT NULL,
        status TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()

init_db()

# HOME PAGE
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        student_name = request.form["student_name"]
        date = request.form["date"]
        status = request.form["status"]

        conn = sqlite3.connect("attendance.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO attendance(student_name, date, status)
        VALUES (?, ?, ?)
        """, (student_name, date, status))

        conn.commit()
        conn.close()

        return redirect("/records")

    return render_template("index.html")

# DISPLAY RECORDS
@app.route("/records")
def records():
    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM attendance
    ORDER BY date DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return render_template("records.html", records=data)

if __name__ == "__main__":
    app.run(debug=True) 