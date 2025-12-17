# app.py - Secure Supabase-enabled Hostel portal with Title support

from datetime import datetime
import os, io, json, time, pathlib
import pandas as pd
import bcrypt

from flask import (
    Flask, render_template, request, send_file,
    redirect, url_for, flash, session, jsonify, send_from_directory
)
from flask_cors import CORS 
from functools import wraps
from dotenv import load_dotenv
from fpdf import FPDF
from supabase import create_client, Client

# ---------------- Load .env ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
env_path = pathlib.Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY")

if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    raise RuntimeError("Missing Supabase credentials")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

# ---------------- Flask Config ----------------
app = Flask(__name__, template_folder=os.path.join(BASE_DIR, "templates"), static_folder=os.path.join(BASE_DIR, "static"))
CORS(app) 
app.url_map.strict_slashes = False 
app.secret_key = os.environ.get("FLASK_SECRET", "replace-this")
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=False)

# ---------------- Admin Config ----------------
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin_hostel")
ADMIN_PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH")
if ADMIN_PASSWORD_HASH: ADMIN_PASSWORD_HASH = ADMIN_PASSWORD_HASH.encode()

# ---------------- Buckets ----------------
STUDENTS_BUCKET = os.environ.get("STUDENTS_BUCKET", "students-data")
SEAT_BUCKET = os.environ.get("SEAT_BUCKET", "seat-config")
CERT_BUCKET = os.environ.get("CERT_BUCKET", "certificates")

# ---------------- Logic Imports ----------------
from eligibility_logic import check_eligibility

# ---------------- Helpers ----------------
def log_roll_entry(roll):
    try: supabase.table("roll_analytics").insert({"roll_number": roll}).execute()
    except: pass

def load_data():
    try:
        data = supabase.storage.from_(STUDENTS_BUCKET).download("students.xlsx")
        return pd.read_excel(io.BytesIO(data))
    except: return pd.DataFrame()

def load_seat_config():
    try:
        data = supabase.storage.from_(SEAT_BUCKET).download("seat_config.json")
        return json.loads(data.decode())
    except: return {}

def save_seat_config(conf):
    supabase.storage.from_(SEAT_BUCKET).upload("seat_config.json", json.dumps(conf).encode(), {"x-upsert": "true"})

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"): return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return wrapper

# ---------------- API Routes (React) ----------------
@app.route("/api/check_eligibility", methods=["POST"])
def check_eligibility_api():
    data = request.get_json()
    if not data: return jsonify({"status": "error"}), 400
    roll = str(data.get("roll", "")).strip()
    if not roll: return jsonify({"status": "error", "message": "Roll required"}), 400

    df = load_data()
    seats = load_seat_config()
    res = check_eligibility(df, roll, seat_config=seats)
    
    if res: log_roll_entry(roll)
    else: return jsonify({"status": "not_found"}), 200
    return jsonify(res)

@app.route("/certificate/<int:roll>")
def certificate(roll):
    df = load_data()
    seats = load_seat_config()
    res = check_eligibility(df, roll, seat_config=seats)
    if not res or res.get("status") != "eligible": return "Not Eligible"

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=18)
    pdf.cell(200, 10, txt="Hostel Eligibility Certificate", ln=True, align="C")
    pdf.ln(10)
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Name: {res.get('name')}", ln=True)
    pdf.cell(200, 10, txt=f"Roll No: {res.get('roll')}", ln=True)
    pdf.cell(200, 10, txt=f"Branch: {res.get('branch')}", ln=True)
    pdf.cell(200, 10, txt="Status: Eligible", ln=True)
    
    return send_file(io.BytesIO(pdf.output(dest="S").encode("latin1")), download_name=f"certificate_{roll}.pdf", as_attachment=True)

# ▼▼▼ UPDATED NOTICE API ▼▼▼
@app.route("/api/notices", methods=["GET"])
def get_notices_api():
    try:
        # Fetch notices from Supabase, newest first
        res = supabase.table("notices").select("*").order("created_at", desc=True).execute()
        return jsonify(res.data)
    except Exception as e:
        print(e)
        return jsonify([])

# ---------------- Admin Routes ----------------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "").encode()
        if username == ADMIN_USERNAME and bcrypt.checkpw(password, ADMIN_PASSWORD_HASH):
            session["admin_logged_in"] = True
            return redirect("/admin")
        flash("Invalid credentials", "danger")
    return render_template("admin_login.html")

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect("/admin/login")

@app.route("/admin")
@login_required
def admin_page():
    seats = load_seat_config()
    # Fetch notices for Admin View
    try:
        notices = supabase.table("notices").select("*").order("created_at", desc=True).execute().data
    except:
        notices = []
    return render_template("admin.html", seats=seats, notices=notices)

# ▼▼▼ UPDATED ADD NOTICE ROUTE ▼▼▼
@app.route("/admin/add_notice", methods=["POST"])
@login_required
def add_notice():
    title = request.form.get("title")     # <--- New
    content = request.form.get("content") # <--- Renamed from message
    category = request.form.get("category", "General")
    
    if title and content:
        supabase.table("notices").insert({
            "title": title,
            "content": content,
            "category": category
        }).execute()
        flash("Notice added!", "success")
    return redirect("/admin")

# Delete Notice
@app.route("/admin/delete_notice/<int:id>")
@login_required
def delete_notice(id):
    supabase.table("notices").delete().eq("id", id).execute()
    flash("Notice deleted.", "info")
    return redirect("/admin")

@app.route("/upload", methods=["POST"])
@login_required
def upload_excel():
    file = request.files.get("file")
    if file:
        supabase.storage.from_(STUDENTS_BUCKET).upload("students.xlsx", file.read(), {"content-type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "x-upsert": "true"})
        flash("Uploaded!", "success")
    return redirect("/admin")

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

# ---------------- React Serving ----------------
REACT_DIST_DIR = os.path.join(pathlib.Path(__file__).parent.parent, "UI", "dist")
@app.route("/", defaults={'path': ''})
@app.route("/<path:path>")
def serve_react(path):
    if path.startswith("api") or path.startswith("admin"): return jsonify({"error": "Not found"}), 404
    if path != "" and os.path.exists(os.path.join(REACT_DIST_DIR, path)): return send_from_directory(REACT_DIST_DIR, path)
    if os.path.exists(os.path.join(REACT_DIST_DIR, "index.html")): return send_from_directory(REACT_DIST_DIR, "index.html")
    return "React Build Not Found", 404

if __name__ == "__main__":
    app.run(debug=True)