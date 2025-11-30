# app.py - Secure Supabase-enabled Hostel portal (use with .env)
from flask import (
    Flask, render_template, request, send_file,
    redirect, url_for, flash, session
)
from functools import wraps
import pandas as pd
from fpdf import FPDF
import json
import os
import io
from dotenv import load_dotenv
import pathlib
import time
import bcrypt

# Supabase client
from supabase import create_client, Client

# ---------------- Load .env (explicit) ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
env_path = pathlib.Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)
print("Loaded .env from:", env_path)

# ---------------- Supabase Setup ----------------
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY")

if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    raise RuntimeError("Missing Supabase credentials. Set SUPABASE_URL and SUPABASE_SERVICE_KEY in your .env.")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

# ---------- CONFIG ----------
app = Flask(__name__, template_folder=os.path.join(BASE_DIR, "templates"), static_folder=os.path.join(BASE_DIR, "static"))

# Security settings
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=False  # Set to True when using HTTPS in production
)

# Secrets and admin credentials
app.secret_key = os.environ.get("FLASK_SECRET", "replace_this_in_production")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin_hostel")
ADMIN_PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH")  # bcrypt hash expected

if ADMIN_PASSWORD_HASH:
    ADMIN_PASSWORD_HASH = ADMIN_PASSWORD_HASH.encode()
else:
    # For safety: don't allow blank plaintext password; require admin hash
    print("WARNING: ADMIN_PASSWORD_HASH not set in .env. Admin login will be disabled until set.")

# buckets
STUDENTS_BUCKET = os.environ.get("STUDENTS_BUCKET", "students-data")
SEAT_BUCKET = os.environ.get("SEAT_BUCKET", "seat-config")
CERT_BUCKET = os.environ.get("CERT_BUCKET", "certificates")

# Try to list buckets for debugging (non-fatal)
try:
    print("Supabase buckets:", supabase.storage.list_buckets())
except Exception as e:
    print("Could not list buckets (permission or network issue):", e)

# ---------------- Helpers ----------------
def load_data():
    try:
        response = supabase.storage.from_(STUDENTS_BUCKET).download("students.xlsx")
        if response is None:
            print("students.xlsx not found in Supabase bucket.")
            return pd.DataFrame(columns=["RollNo", "Name", "Branch", "Category", "Gender", "CPI"])
        buf = io.BytesIO(response)
        return pd.read_excel(buf)
    except Exception as e:
        print("Error loading students.xlsx from Supabase:", e)
        return pd.DataFrame(columns=["RollNo", "Name", "Branch", "Category", "Gender", "CPI"])


def load_seat_config():
    try:
        response = supabase.storage.from_(SEAT_BUCKET).download("seat_config.json")
        if response is None:
            print("seat_config.json not found; using default.")
            return {"EE": {"Open": 6, "OBC-NCL": 4, "SC": 2, "ST": 5}}
        text = response.decode("utf-8") if isinstance(response, (bytes, bytearray)) else str(response)
        return json.loads(text)
    except Exception as e:
        print("Error loading seat_config.json:", e)
        return {"EE": {"Open": 6, "OBC-NCL": 4, "SC": 2, "ST": 5}}


def save_seat_config(conf: dict):
    content = json.dumps(conf, indent=2).encode("utf-8")
    try:
        supabase.storage.from_(SEAT_BUCKET).upload(
            "seat_config.json",
            content,
            {"content-type": "application/json", "x-upsert": "true"}
        )
        return True
    except Exception as e:
        print("Error saving seat_config:", e)
        return False

# eligibility logic
from eligibility_logic import check_eligibility

# ---------------- Auth / brute-force protection ----------------
login_attempts = {}  # simple in-memory tracker: {ip: {count, first_ts}}
MAX_ATTEMPTS = 5
BLOCK_SECONDS = 10 * 60  # 10 minutes


def is_blocked(ip):
    rec = login_attempts.get(ip)
    if not rec:
        return False
    if rec.get("count", 0) >= MAX_ATTEMPTS and (time.time() - rec.get("first_ts", 0)) < BLOCK_SECONDS:
        return True
    if (time.time() - rec.get("first_ts", 0)) >= BLOCK_SECONDS:
        # reset
        login_attempts.pop(ip, None)
        return False
    return False


def record_failed_attempt(ip):
    now = time.time()
    rec = login_attempts.get(ip)
    if not rec:
        login_attempts[ip] = {"count": 1, "first_ts": now}
    else:
        rec["count"] = rec.get("count", 0) + 1

# ---------------- Auth decorator ----------------
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Please log in to access admin panel.", "danger")
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return wrapper

# ---------------- Routes ----------------
@app.route("/")
def dashboard():
    return render_template("dashboard.html")


@app.route("/result", methods=["POST"])
def result():
    roll = request.form.get("roll", "").strip()
    if not roll:
        flash("Please enter a roll number.", "warning")
        return redirect(url_for("dashboard"))
    df = load_data()
    seats = load_seat_config()
    res = check_eligibility(df, roll, seat_config=seats)
    if not res:
        flash("Student not found or error computing eligibility.", "danger")
        return redirect(url_for("dashboard"))
    return render_template("result.html", res=res)


# ----- Secure Admin Login -----
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    # If admin hash not set, disable login
    if not ADMIN_PASSWORD_HASH:
        flash("Admin login is disabled. Contact the administrator.", "danger")
        return render_template("admin_login.html")

    client_ip = request.remote_addr or "unknown"
    if is_blocked(client_ip):
        flash("Too many failed attempts. Try again later.", "danger")
        return render_template("admin_login.html")

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").encode()

        # check username
        if username != ADMIN_USERNAME:
            record_failed_attempt(client_ip)
            flash("Invalid username or password", "danger")
            return render_template("admin_login.html")

        # check password hash
        try:
            if not bcrypt.checkpw(password, ADMIN_PASSWORD_HASH):
                record_failed_attempt(client_ip)
                flash("Invalid username or password", "danger")
                return render_template("admin_login.html")
        except Exception as e:
            print("Error checking password hash:", e)
            flash("Authentication error", "danger")
            return render_template("admin_login.html")

        # successful login
        session["admin_logged_in"] = True
        flash("Logged in successfully!", "success")
        return redirect(url_for("admin_page"))

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    flash("Logged out successfully.", "info")
    return redirect(url_for("admin_login"))


# ----- Admin Panel -----
@app.route("/admin")
@login_required
def admin_page():
    seats = load_seat_config()
    return render_template("admin.html", seats=seats)


@app.route("/upload", methods=["POST"])
@login_required
def upload_excel():
    file = request.files.get("file")
    if not file:
        flash("No file uploaded", "danger")
        return redirect(url_for("admin_page"))

    file_bytes = file.read()
    if not file_bytes:
        flash("Uploaded file is empty", "danger")
        return redirect(url_for("admin_page"))

    try:
        supabase.storage.from_(STUDENTS_BUCKET).upload(
            "students.xlsx",
            file_bytes,
            {"content-type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "x-upsert": "true"}
        )
        flash("Student Excel uploaded to cloud!", "success")
    except Exception as e:
        flash("Upload failed: " + str(e), "danger")
    return redirect(url_for("admin_page"))


@app.route("/update_seats", methods=["POST"])
@login_required
def update_seats():
    new_seats = {}
    for key, value in request.form.items():
        if not key.startswith("seats-"):
            continue
        parts = key.split("-", 2)
        if len(parts) != 3:
            continue
        _, branch, category = parts
        try:
            val = int(value)
        except Exception:
            val = 0
        new_seats.setdefault(branch, {})[category] = val

    if new_seats:
        ok = save_seat_config(new_seats)
        if ok:
            flash("Seat configuration updated.", "success")
        else:
            flash("Failed to save seat config.", "danger")
    else:
        flash("No valid seat data submitted.", "warning")
    return redirect(url_for("admin_page"))


@app.route("/download_selected")
@login_required
def download_selected():
    df = load_data()
    if df.empty:
        flash("No student data available to select.", "warning")
        return redirect(url_for("admin_page"))

    seats = load_seat_config()
    rows = []
    for branch, cat_map in seats.items():
        for category, n in cat_map.items():
            group = df[
                (df["Branch"] == branch) &
                (df["Category"].astype(str).str.strip().str.lower() == str(category).strip().lower()) &
                (df["Gender"].astype(str).str.strip().str.lower() == "male")
            ].copy()
            if group.empty:
                continue
            group["CPI_sort"] = pd.to_numeric(group["CPI"], errors="coerce").fillna(0.0)
            group = group.sort_values(by="CPI_sort", ascending=False)
            selected = group.head(int(n) if pd.notna(n) else 0)
            if not selected.empty:
                rows.append(selected.drop(columns=["CPI_sort"]))

    out = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
    if out.empty:
        flash("No students matched the selection criteria.", "info")
        return redirect(url_for("admin_page"))

    out_file = os.path.join(BASE_DIR, "selected_students.xlsx")
    out.to_excel(out_file, index=False)
    return send_file(out_file, as_attachment=True)


@app.route("/certificate/<int:roll>")
def certificate(roll):
    df = load_data()
    seats = load_seat_config()
    res = check_eligibility(df, roll, seat_config=seats)
    if not res or res.get("status") != "eligible":
        return "<h3>Certificate is only available for eligible students.</h3>"

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=18)
    pdf.cell(200, 10, txt="Hosteller Eligibility Certificate", ln=True, align="C")
    pdf.ln(10)
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Name: {res.get('name')}", ln=True)
    pdf.cell(200, 10, txt=f"Roll No: {res.get('roll')}", ln=True)
    pdf.cell(200, 10, txt=f"Branch: {res.get('branch')}", ln=True)
    pdf.cell(200, 10, txt=f"Category: {res.get('category')}", ln=True)
    pdf.cell(200, 10, txt=f"Rank: {res.get('rank')} (Top {res.get('total_seats')})", ln=True)
    pdf.cell(200, 10, txt="Status: Eligible to get Hostel", ln=True)

    pdf_bytes = pdf.output(dest="S").encode("latin1")
    try:
        supabase.storage.from_(CERT_BUCKET).upload(
            f"certificate_{roll}.pdf",
            pdf_bytes,
            {"content-type": "application/pdf", "x-upsert": "true"}
        )
    except Exception as e:
        print("Warning: couldn't upload certificate to Supabase:", e)

    return send_file(io.BytesIO(pdf_bytes), download_name=f"certificate_{roll}.pdf", as_attachment=True)


# ---------------- Run ----------------
if __name__ == "__main__":
    app.run(debug=True)

