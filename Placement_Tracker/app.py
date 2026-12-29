"""Placement question board with temporary student verification."""

import os
from pathlib import Path

import pandas as pd
from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key-change-later")

DATABASE_DIR = BASE_DIR / "database"
STUDENTS_FILE = DATABASE_DIR / "students.csv"
QUESTIONS_FILE = DATABASE_DIR / "Placement_Questions_Extracted.csv"

STUDENT_COLUMNS = ["Roll_Number", "Student_Name", "Email", "Section", "Specialization", "Mentor"]
QUESTION_COLUMNS = ["company", "round", "question", "date"]


def load_students():
    if not STUDENTS_FILE.exists():
        return pd.DataFrame(columns=STUDENT_COLUMNS)
    frame = pd.read_csv(STUDENTS_FILE, dtype=str).fillna("")
    frame.columns = frame.columns.str.strip()
    for col in STUDENT_COLUMNS:
        if col not in frame.columns:
            frame[col] = ""
    frame["Roll_Number"] = frame["Roll_Number"].astype(str).str.strip().str.upper()
    frame["Email"] = frame["Email"].astype(str).str.strip().str.lower()
    return frame


def load_questions():
    """Read on each request so changes to the extracted CSV appear live."""
    if not QUESTIONS_FILE.exists():
        return pd.DataFrame(columns=QUESTION_COLUMNS)
    frame = pd.read_csv(QUESTIONS_FILE).fillna("")
    frame.columns = frame.columns.str.strip()
    # Accommodate CSVs that use display-case headers while the app uses stable keys.
    aliases = {column.lower().strip(): column for column in frame.columns}
    rename = {}
    for expected in QUESTION_COLUMNS:
        actual = aliases.get(expected.lower())
        if actual:
            rename[actual] = expected
    frame = frame.rename(columns=rename)
    for col in QUESTION_COLUMNS:
        if col not in frame.columns:
            frame[col] = ""
        frame[col] = frame[col].astype(str).str.strip()
    return frame


def public_question_rows(frame):
    """Remove blank and spreadsheet status placeholders from the question board."""
    placeholders = {"pending", "awaited", "na", "n/a", "false", "true", "#name?"}
    values = frame["question"].astype(str).str.strip()
    return frame[(values != "") & (~values.str.lower().isin(placeholders))]


students_df = load_students()
questions_df = load_questions()
print("Student records loaded:", len(students_df))
print("Interview questions loaded:", len(questions_df))
print("Companies covered:", questions_df["company"].nunique())


def user_object(student):
    """Provide the attribute-style user object expected by the templates."""
    return type("User", (), {**student, "is_admin": False})()


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        roll_number = request.form.get("roll_number", "").strip().upper()
        match = students_df[
            (students_df["Email"] == email) & (students_df["Roll_Number"] == roll_number)
        ]
        if not match.empty:
            student = match.iloc[0]
            session.clear()
            session["student"] = {
                "name": student["Student_Name"] or "Student",
                "roll_number": student["Roll_Number"],
                "section": student["Section"],
                "specialization": student["Specialization"],
                "mentor": student["Mentor"],
                "email": student["Email"],
            }
            return redirect(url_for("dashboard"))
        flash("Student verification failed. Check your details.", "error")
    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "student" not in session:
        return redirect(url_for("login"))
    questions = load_questions()
    records = public_question_rows(questions).to_dict(orient="records")
    greeting = "morning"
    return render_template(
        "dashboard.html",
        current_user=user_object(session["student"]),
        question_count=len(records),
        company_count=questions.loc[questions["company"] != "", "company"].nunique(),
        round_count=questions.loc[questions["round"] != "", "round"].nunique(),
        recent_questions=records[-3:][::-1],
        greeting=greeting,
    )


@app.route("/questions")
def questions():
    if "student" not in session:
        return redirect(url_for("login"))
    frame = load_questions()
    frame = public_question_rows(frame)
    question_records = frame.to_dict(orient="records")
    companies = sorted(value for value in frame["company"].dropna().unique().tolist() if value)
    rounds = sorted(value for value in frame["round"].dropna().unique().tolist() if value)
    return render_template(
        "questions.html",
        current_user=user_object(session["student"]),
        questions=question_records,
        companies=companies,
        rounds=rounds,
    )


@app.route("/api/questions")
def questions_api():
    if "student" not in session:
        return jsonify({"error": "login_required"}), 401
    frame = load_questions()
    frame = public_question_rows(frame)
    return jsonify({"questions": frame.to_dict(orient="records")})


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0").lower() in {"1", "true", "yes"})
