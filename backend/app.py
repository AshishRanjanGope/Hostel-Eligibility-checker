# =========================================================
# app.py - The "Union" Version (CORRECTED)
# Features: Secure Admin, Analytics (RPC), Notices, PDF, Excel Logic, Hybrid API
# =========================================================

import os
import io
import json
import time
import pathlib
import pandas as pd
import bcrypt
from datetime import datetime
from functools import wraps

from flask import (
    Flask, render_template, request, send_file,
    redirect, url_for, flash, session, jsonify, send_from_directory
)
from flask_cors import CORS
from fpdf import FPDF
from dotenv import load_dotenv

# Supabase
from supabase import create_client, Client

# ---------------- 1. CONFIG & SETUP ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
env_path = pathlib.Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

# Supabase Credentials
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY")

if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    raise RuntimeError("Missing Supabase credentials in .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

# Flask Setup
app = Flask(
    __name__, 
    template_folder=os.path.join(BASE_DIR, "templates"), 
    static_folder=os.path.join(BASE_DIR, "static")
)
CORS(app) # Enable CORS for React Frontend
app.url_map.strict_slashes = False

app.secret_key = os.environ["FLASK_SECRET"]

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=(
        os.environ.get("COOKIE_SECURE", "false").lower()
        == "true"
    )
)

# Admin Credentials
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin_hostel")
ADMIN_PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH")
if ADMIN_PASSWORD_HASH:
    ADMIN_PASSWORD_HASH = ADMIN_PASSWORD_HASH.encode()

# Storage Buckets
STUDENTS_BUCKET = os.environ.get("STUDENTS_BUCKET", "students-data")
SEAT_BUCKET = os.environ.get("SEAT_BUCKET", "seat-config")
CERT_BUCKET = os.environ.get("CERT_BUCKET", "certificates")

# Import Logic (Ensure eligibility_logic.py exists in the same folder)
try:
    from eligibility_logic import check_eligibility
except ImportError:
    print("WARNING: eligibility_logic.py not found. Checks will fail.")
    def check_eligibility(*args, **kwargs): return None


# ---------------- 2. SECURITY (Brute Force Protection) ----------------
login_attempts = {}
MAX_ATTEMPTS = 5
BLOCK_SECONDS = 600  # 10 minutes

def is_blocked(ip):
    rec = login_attempts.get(ip)
    if not rec: return False
    if rec["count"] >= MAX_ATTEMPTS and (time.time() - rec["first_ts"]) < BLOCK_SECONDS:
        return True
    if (time.time() - rec["first_ts"]) >= BLOCK_SECONDS:
        login_attempts.pop(ip, None) # Reset
        return False
    return False

def record_failed_attempt(ip):
    now = time.time()
    rec = login_attempts.get(ip)
    if not rec:
        login_attempts[ip] = {"count": 1, "first_ts": now}
    else:
        rec["count"] += 1


# ---------------- 3. DATA HELPERS ----------------
def load_data():
    """Download and parse Excel from Supabase"""
    try:
        response = supabase.storage.from_(STUDENTS_BUCKET).download("students.xlsx")
        return pd.read_excel(io.BytesIO(response))
    except Exception as e:
        print("Error loading data:", e)
        return pd.DataFrame()

def load_seat_config():
    """Load JSON config from Supabase"""
    try:
        response = supabase.storage.from_(SEAT_BUCKET).download("seat_config.json")
        return json.loads(response.decode())
    except:
        # Default fallback
        return {"EE": {"Open": 6, "GEN-EWS": 1,"OBC-NCL": 4, "SC": 2, "ST": 5}}

def load_girls_seat_config():
    """Load Girls JSON config from Supabase or Local fallback"""
    try:
        response = supabase.storage.from_(SEAT_BUCKET).download("girls_seat_config.json")
        return json.loads(response.decode())
    except:
        girls_config_path = os.path.join(BASE_DIR, "girls_seat_config.json")
        if os.path.exists(girls_config_path):
            with open(girls_config_path, "r") as f:
                return json.load(f)
        return {"EE": {"Open": 10}, "CS": {"Open": 15}, "ME": {"Open": 5}, "CE": {"Open": 8}}

def save_seat_config(conf):
    """Upload JSON config to Supabase"""
    try:
        supabase.storage.from_(SEAT_BUCKET).upload(
            "seat_config.json", 
            json.dumps(conf).encode(), 
            {"content-type": "application/json", "x-upsert": "true"}
        )
        return True
    except Exception as e:
        print("Save Config Error:", e)
        return False

def log_roll_entry(roll):
    """Log analytics for specific roll number"""
    try:
        supabase.table("roll_analytics").insert({"roll_number": roll}).execute()
    except Exception as e:
        print("Analytics Log Error:", e)

def normalize_rpc(val, key=None):
    """Helper to clean up Supabase RPC responses"""
    if isinstance(val, int): return val
    if isinstance(val, list) and val:
        return val[0].get(key, 0) if key else val
    return 0


# ---------------- 4. AUTH DECORATOR ----------------
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Please log in first.", "danger")
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return wrapper


# ---------------- 5. PUBLIC ROUTES (Hybrid: SSR + API) ----------------

# A. SSR Dashboard (Legacy/Admin Fallback)
@app.route("/")
def dashboard():
    return render_template("dashboard.html")

# B. API: Check Eligibility (For React)
@app.route("/api/check_eligibility", methods=["POST"])
def check_eligibility_api():
    data = request.get_json()
    if not data: return jsonify({"status": "error", "message": "No data"}), 400
    
    roll = str(data.get("roll", "")).strip()
    if not roll: return jsonify({"status": "error", "message": "Roll required"}), 400

    hostel_type = data.get("hostel_type", "boys")

    df = load_data()
    seats = load_seat_config() if hostel_type == "boys" else load_girls_seat_config()
    res = check_eligibility(df, roll, seat_config=seats, hostel_type=hostel_type)

    if res:
        log_roll_entry(roll) # Analytics
        return jsonify(res)
    return jsonify({"status": "not_found"}), 200

# C. SSR: Result Page (Legacy Support)
@app.route("/result", methods=["POST"])
def result():
    roll = request.form.get("roll", "").strip()
    if not roll:
        flash("Please enter a roll number.", "warning")
        return redirect(url_for("dashboard"))

    df = load_data()
    seats = load_seat_config()
    res = check_eligibility(df, roll, seat_config=seats, hostel_type="boys")

    if not res:
        flash("Student not found.", "danger")
        return redirect(url_for("dashboard"))
    
    log_roll_entry(roll) # Analytics
    return render_template("result.html", res=res)

# D. Certificate Download
@app.route("/certificate/<int:roll>")
def certificate(roll):
    df = load_data()
    seats = load_seat_config()
    res = check_eligibility(df, roll, seat_config=seats, hostel_type="boys")

    if not res or res.get("status") != "eligible":
        return "<h3>Certificate denied. Student not eligible.</h3>", 403

    # Generate PDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=18)
    pdf.cell(200, 10, txt="Hostel Eligibility Certificate", ln=True, align="C")
    pdf.ln(10)
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Name: {res.get('name')}", ln=True)
    pdf.cell(200, 10, txt=f"Roll No: {res.get('roll')}", ln=True)
    pdf.cell(200, 10, txt=f"Branch: {res.get('branch')}", ln=True)
    pdf.cell(200, 10, txt=f"Category: {res.get('category')}", ln=True)
    pdf.cell(200, 10, txt="Status: Eligible", ln=True)
    
    # Return as download
    return send_file(
        io.BytesIO(pdf.output(dest="S").encode("latin1")), 
        download_name=f"certificate_{roll}.pdf", 
        as_attachment=True
    )

# E. Notices API (Public)
@app.route("/api/notices", methods=["GET"])
def get_notices_api():
    try:
        res = supabase.table("notices").select("*").order("created_at", desc=True).execute()
        return jsonify(res.data)
    except Exception as e:
        print("Notice Error:", e)
        return jsonify([])


@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "healthy"
    }), 200

# ---------------- 6. ADMIN ROUTES ----------------

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if not ADMIN_PASSWORD_HASH:
        return "Admin login disabled (No Hash Set)"

    client_ip = request.remote_addr or "unknown"
    
    # 1. Check Block
    if is_blocked(client_ip):
        flash("Too many failed attempts. Try again later.", "danger")
        return render_template("admin_login.html")

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").encode()

        # 2. Verify
        if username == ADMIN_USERNAME and bcrypt.checkpw(password, ADMIN_PASSWORD_HASH):
            session["admin_logged_in"] = True
            return redirect(url_for("admin_page"))
        
        # 3. Fail
        record_failed_attempt(client_ip)
        flash("Invalid credentials", "danger")

    return render_template("admin_login.html")

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for("admin_login"))

@app.route("/admin")
@login_required
def admin_page():
    # 1. Load Seats
    seats = load_seat_config()
    
    # 2. Load Notices
    try:
        notices = supabase.table("notices").select("*").order("created_at", desc=True).execute().data
    except:
        notices = []
        
    return render_template("admin.html", seats=seats, notices=notices)

# --- Admin Actions ---

@app.route("/upload", methods=["POST"])
@login_required
def upload_excel():
    file = request.files.get("file")
    if file:
        supabase.storage.from_(STUDENTS_BUCKET).upload(
            "students.xlsx", 
            file.read(), 
            {"content-type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "x-upsert": "true"}
        )
        flash("Excel Uploaded Successfully!", "success")
    else:
        flash("No file selected", "warning")
    return redirect(url_for("admin_page"))

@app.route("/update_seats", methods=["POST"])
@login_required
def update_seats():
    new_seats = {}
    for key, value in request.form.items():
        if key.startswith("seats-"):
            parts = key.split("-")
            # Handle cases where branch name might have hyphens (unlikely but safe)
            if len(parts) >= 3:
                branch = parts[1]
                category = parts[2]
                new_seats.setdefault(branch, {})[category] = int(value)
    
    if new_seats:
        save_seat_config(new_seats)
        flash("Seat configuration updated.", "success")
    return redirect(url_for("admin_page"))

@app.route("/admin/add_notice", methods=["POST"])
@login_required
def add_notice():
    title = request.form.get("title")
    content = request.form.get("content")
    category = request.form.get("category", "General")
    
    if title and content:
        supabase.table("notices").insert({
            "title": title, "content": content, "category": category
        }).execute()
        flash("Notice published.", "success")
    else:
        flash("Title and Content are required.", "warning")
    return redirect(url_for("admin_page"))

@app.route("/admin/delete_notice/<int:id>")
@login_required
def delete_notice(id):
    supabase.table("notices").delete().eq("id", id).execute()
    flash("Notice deleted.", "info")
    return redirect(url_for("admin_page"))

@app.route("/download_selected")
@login_required
def download_selected():
    """Generates Excel of only Eligible Students (Two-Pass Logic + Smart Columns)"""
    df = load_data()
    seats = load_seat_config()
    
    if df.empty:
        flash("Student database is empty.", "warning")
        return redirect(url_for("admin_page"))

    # --- 1. SMART COLUMN DETECTION (Same as eligibility_logic.py) ---
    df.columns = df.columns.str.strip()
    
    def get_col_fuzzy(keyword, exclude=[]):
        for c in df.columns:
            cl = c.lower()
            if keyword in cl and not any(bad in cl for bad in exclude):
                return c
        return None

    # Detect Columns
    col_map = {
        "roll": get_col_fuzzy("roll") or "Roll No",
        "name": get_col_fuzzy("name", exclude=["file", "doc"]) or "Name",
        "cpi": get_col_fuzzy("cpi") or get_col_fuzzy("cgpa") or "CPI",
        "branch": get_col_fuzzy("branch") or get_col_fuzzy("dept") or "Branch",
        "category": get_col_fuzzy("cat") or "Category",
        "gender": get_col_fuzzy("gen") or get_col_fuzzy("sex") or "Gender"
    }

    # Normalize Data for Processing
    df["_cpi"] = pd.to_numeric(df[col_map["cpi"]], errors='coerce').fillna(0.0)
    df["_branch"] = df[col_map["branch"]].astype(str).str.strip()
    df["_category"] = df[col_map["category"]].astype(str).str.strip()
    df["_gender"] = df[col_map["gender"]].astype(str).str.strip().str.lower()

    # --- 2. BATCH ALLOCATION LOGIC ---
    final_rows = []
    
    # Process each branch independently
    unique_branches = df["_branch"].unique()
    
    for branch in unique_branches:
        if branch not in seats: continue # Skip branches with no config
        
        # Get seats for this branch
        branch_seats = seats[branch]
        total_open = int(branch_seats.get("Open", branch_seats.get("General", 0)))
        
        # Get Merit List for Branch (Male Only)
        branch_df = df[
            (df["_branch"] == branch) & 
            (df["_gender"] == "male")
        ].sort_values(by="_cpi", ascending=False).copy()
        
        if branch_df.empty: continue

        # PASS 1: OPEN SEAT WINNERS
        # The top N students get Open seats regardless of category
        open_winners = branch_df.head(total_open).copy()
        open_winners["Allocated_Category"] = "Open"
        final_rows.append(open_winners)
        
        # PASS 2: CATEGORY SEAT WINNERS
        # Remove open winners from the pool
        remaining_students = branch_df.iloc[total_open:].copy()
        
        # Check specific categories defined in config
        for cat_name, seat_count in branch_seats.items():
            if cat_name in ["Open", "General"]: continue # Skip Open (already done)
            
            # Filter remaining students for THIS category
            cat_pool = remaining_students[remaining_students["_category"] == cat_name].sort_values(by="_cpi", ascending=False)
            
            # Take Top N
            cat_winners = cat_pool.head(int(seat_count)).copy()
            if not cat_winners.empty:
                cat_winners["Allocated_Category"] = cat_name
                final_rows.append(cat_winners)

    if not final_rows:
        flash("No students eligible based on current criteria.", "warning")
        return redirect(url_for("admin_page"))

    # --- 3. EXPORT TO EXCEL ---
    out = pd.concat(final_rows, ignore_index=True)
    
    # Clean up temporary columns before exporting
    export_cols = [col_map["roll"], col_map["name"], col_map["branch"], col_map["category"], col_map["cpi"], "Allocated_Category"]
    out = out[export_cols] # Keep only relevant columns

    # Save to memory buffer
    output = io.BytesIO()
    # Using 'xlsxwriter' engine (Make sure to install XlsxWriter via pip)
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        out.to_excel(writer, index=False, sheet_name='Selected_Students')
    output.seek(0)
    
    return send_file(output, download_name="selected_students.xlsx", as_attachment=True)


# ---------------- 7. ANALYTICS API (Supabase RPC) ----------------
@app.route("/admin/analytics")
def admin_analytics():
    if not session.get("admin_logged_in"):
        return jsonify({"error": "unauthorized"}), 401

    try:
        today_raw = supabase.rpc("count_today", {}).execute().data
        week_raw = supabase.rpc("count_week", {}).execute().data
        month_raw = supabase.rpc("count_month", {}).execute().data
        daily = supabase.rpc("daily_counts", {}).execute().data
        # --- NEW: Weekly Trend Data ---
        weekly = supabase.rpc("weekly_counts", {}).execute().data

        unique_raw = supabase.rpc("unique_roll_count", {}).execute().data
        monthly = supabase.rpc("monthly_counts", {}).execute().data

        return jsonify({
            # FIXED: Was normalize(), changed to normalize_rpc()
            "today": normalize_rpc(today_raw, "count_today"),
            "week": normalize_rpc(week_raw, "count_week"),
            "month": normalize_rpc(month_raw, "count_month"),
            "unique": normalize_rpc(unique_raw),
            "daily": daily or [],
            "weekly": weekly or [], # Added weekly here
            "monthly": monthly or []
        })
    except Exception as e:
        print("Analytics Error:", e)
        return jsonify({"error": "Failed to fetch analytics", "details": str(e)})


# ---------------- 8. REACT SERVING ----------------
# If you build React to 'UI/dist', this will serve it.
REACT_DIST_DIR = os.path.join(pathlib.Path(__file__).parent.parent, "UI", "dist")

@app.route("/", defaults={'path': ''})
@app.route("/<path:path>")
def serve_react(path):
    if path.startswith("api") or path.startswith("admin"):
        return jsonify({"error": "Not found"}), 404
        
    if path != "" and os.path.exists(os.path.join(REACT_DIST_DIR, path)):
        return send_from_directory(REACT_DIST_DIR, path)
        
    # If React index exists, serve it.
    if os.path.exists(os.path.join(REACT_DIST_DIR, "index.html")):
        return send_from_directory(REACT_DIST_DIR, "index.html")
    
    # Fallback to legacy dashboard if React not built
    return redirect(url_for("dashboard"))


# ---------------- RUN ----------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )