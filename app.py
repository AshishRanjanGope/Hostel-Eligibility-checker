# app.py - Secure Supabase-enabled Hostel portal

from datetime import datetime
import os, io, json, time, pathlib
import pandas as pd
import bcrypt

from flask import (
    Flask, render_template, request, send_file,
    redirect, url_for, flash, session, jsonify
)
from functools import wraps
from dotenv import load_dotenv
from fpdf import FPDF

# Supabase
from supabase import create_client, Client

# --------------------------------------------------
# Load .env
# --------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
env_path = pathlib.Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY")

if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    raise RuntimeError("Missing Supabase credentials")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

# --------------------------------------------------
# Flask App
# --------------------------------------------------
app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

app.url_map.strict_slashes = False  # 🔥 IMPORTANT FIX

app.secret_key = os.environ.get("FLASK_SECRET", "replace-this")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=False
)

# --------------------------------------------------
# Admin Credentials
# --------------------------------------------------
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin_hostel")
ADMIN_PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH")

if ADMIN_PASSWORD_HASH:
    ADMIN_PASSWORD_HASH = ADMIN_PASSWORD_HASH.encode()
else:
    print("WARNING: ADMIN_PASSWORD_HASH not set")

# --------------------------------------------------
# Buckets
# --------------------------------------------------
STUDENTS_BUCKET = os.environ.get("STUDENTS_BUCKET", "students-data")
SEAT_BUCKET = os.environ.get("SEAT_BUCKET", "seat-config")
CERT_BUCKET = os.environ.get("CERT_BUCKET", "certificates")

# --------------------------------------------------
# Helpers
# --------------------------------------------------
def log_roll_entry(roll):
    supabase.table("roll_analytics").insert({
        "roll_number": roll
    }).execute()


def load_data():
    try:
        data = supabase.storage.from_(STUDENTS_BUCKET).download("students.xlsx")
        return pd.read_excel(io.BytesIO(data))
    except Exception:
        return pd.DataFrame()


def load_seat_config():
    try:
        data = supabase.storage.from_(SEAT_BUCKET).download("seat_config.json")
        return json.loads(data.decode())
    except Exception:
        return {}


def save_seat_config(conf):
    supabase.storage.from_(SEAT_BUCKET).upload(
        "seat_config.json",
        json.dumps(conf).encode(),
        {"x-upsert": "true"}
    )

# --------------------------------------------------
# Eligibility Logic
# --------------------------------------------------
from eligibility_logic import check_eligibility

# --------------------------------------------------
# Auth Helpers
# --------------------------------------------------
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return wrapper

# --------------------------------------------------
# Routes
# --------------------------------------------------
@app.route("/")
def dashboard():
    return render_template("dashboard.html")


@app.route("/result", methods=["POST"])
def result():
    roll = request.form.get("roll", "").strip()
    if not roll:
        flash("Enter roll number", "danger")
        return redirect("/")

    df = load_data()
    seats = load_seat_config()
    res = check_eligibility(df, roll, seat_config=seats)

    if not res:
        flash("Student not found", "danger")
        return redirect("/")

    log_roll_entry(roll)
    return render_template("result.html", res=res)


# --------------------------------------------------
# Admin Login
# --------------------------------------------------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "").encode()

        if username != ADMIN_USERNAME:
            flash("Invalid credentials", "danger")
            return render_template("admin_login.html")

        if not bcrypt.checkpw(password, ADMIN_PASSWORD_HASH):
            flash("Invalid credentials", "danger")
            return render_template("admin_login.html")

        session["admin_logged_in"] = True
        return redirect("/admin")

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect("/admin/login")


# --------------------------------------------------
# Admin Dashboard
# --------------------------------------------------
@app.route("/admin")
@login_required
def admin_page():
    seats = load_seat_config()
    return render_template("admin.html", seats=seats)


# --------------------------------------------------
# 🔥 ANALYTICS API (FIXED)
# --------------------------------------------------
@app.route("/admin/analytics")
def admin_analytics():
    if not session.get("admin_logged_in"):
        return jsonify({"error": "unauthorized"}), 401

    today_raw = supabase.rpc("count_today").execute().data
    week_raw = supabase.rpc("count_week").execute().data
    month_raw = supabase.rpc("count_month").execute().data
    daily = supabase.rpc("daily_counts").execute().data

    unique_raw = supabase.rpc("unique_roll_count").execute().data

    def normalize(val, key=None):
        if isinstance(val, int):
            return val
        if isinstance(val, list) and val:
            return val[0].get(key, 0)
        return 0
    
    monthly = supabase.rpc("monthly_counts").execute().data


    return jsonify({
        "today": normalize(today_raw, "count_today"),
        "week": normalize(week_raw, "count_week"),
        "month": normalize(month_raw, "count_month"),
        "unique": normalize(unique_raw),
        "daily": daily or [],
        "monthly": monthly or []

    })




# --------------------------------------------------
# Seat Update
# --------------------------------------------------
@app.route("/update_seats", methods=["POST"])
@login_required
def update_seats():
    new_seats = {}

    for k, v in request.form.items():
        if k.startswith("seats-"):
            _, branch, cat = k.split("-", 2)
            new_seats.setdefault(branch, {})[cat] = int(v)

    save_seat_config(new_seats)
    flash("Seats updated", "success")
    return redirect("/admin")


# --------------------------------------------------
# Run
# --------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
