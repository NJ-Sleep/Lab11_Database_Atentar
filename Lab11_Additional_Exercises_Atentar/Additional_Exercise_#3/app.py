from flask import Flask, render_template, request, redirect, flash
from werkzeug.utils import secure_filename
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "secretkey"

UPLOAD_FOLDER = "static/uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# CREATE DATABASE
def init_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        display_name TEXT,
        image_filename TEXT
    )
    """)

    # INSERT DEFAULT USER
    cursor.execute("""
    INSERT OR IGNORE INTO users(id, display_name, image_filename)
    VALUES (1, 'Default User', 'default.png')
    """)

    conn.commit()
    conn.close()

init_db()

# FILE VALIDATION
def allowed_file(filename):
    return "." in filename and \
           filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# PROFILE PAGE
@app.route("/", methods=["GET", "POST"])
def profile():

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    if request.method == "POST":

        display_name = request.form["display_name"]
        file = request.files["image"]

        filename = None

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

            cursor.execute("""
            UPDATE users
            SET display_name=?, image_filename=?
            WHERE id=1
            """, (display_name, filename))

            conn.commit()

            flash("Profile updated successfully!")

            conn.close()

            return redirect("/dashboard")

    cursor.execute("SELECT * FROM users WHERE id=1")
    user = cursor.fetchone()

    conn.close()

    return render_template("profile.html", user=user)

# DASHBOARD
@app.route("/dashboard")
def dashboard():

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE id=1")
    user = cursor.fetchone()

    conn.close()

    return render_template("dashboard.html", user=user)

if __name__ == "__main__":
    app.run(debug=True)