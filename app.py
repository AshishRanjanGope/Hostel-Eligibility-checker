from flask import Flask, render_template, request, send_file, redirect, url_for, flash
import pandas as pd
from eligibility_logic import check_eligibility
from fpdf import FPDF
import json
import os

app = Flask(__name__)
app.secret_key = "change_this_to_a_random_secret"
DATA_FILE = "students.xlsx"
SEAT_CONFIG_FILE = "seat_config.json"

# ----------------------
# Helpers
# ----------------------

def load_data():
    try:
        return pd.read_excel(DATA_FILE)
    except Exception:
        return pd.DataFrame()


def load_seat_config():
    # returns a dict of seats; creates default if missing
    if not os.path.exists(SEAT_CONFIG_FILE):
        default = {"EE": {"Open": 6, "OBC-NCL": 4, "SC": 2, "ST": 5}}
        with open(SEAT_CONFIG_FILE, "w") as f:
            json.dump(default, f, indent=2)
        return default

    with open(SEAT_CONFIG_FILE, "r") as f:
        return json.load(f)


def save_seat_config(conf):
    with open(SEAT_CONFIG_FILE, "w") as f:
        json.dump(conf, f, indent=2)

# ----------------------
# Routes
# ----------------------

@app.route("/")
def dashboard():
    return render_template("dashboard.html")


@app.route("/result", methods=["POST"])
def result():
    roll = request.form.get("roll", "").strip()
    df = load_data()
    seats = load_seat_config()

    # Pass seat config to eligibility logic via module import (eligibility_logic loads seat_config itself)
    res = check_eligibility(df, roll, seat_config=seats)

    return render_template("result.html", res=res)


@app.route("/admin")
def admin_page():
    # Admin page shows upload and seat config editor
    seats = load_seat_config()
    return render_template("admin.html", seats=seats)


@app.route("/upload", methods=["POST"])
def upload_excel():
    file = request.files.get("file")
    if not file:
        flash("No file provided", "danger")
        return redirect(url_for("admin_page"))

    filename = DATA_FILE
    file.save(filename)
    flash("Excel updated successfully!", "success")
    return redirect(url_for("admin_page"))


@app.route("/update_seats", methods=["POST"])
def update_seats():
    # Expect form data like seats[EE][General] = 6
    seats = load_seat_config()
    # Build new seats dict from form
    new_seats = {}

    # We accept a JSON payload OR form fields
    if request.is_json:
        new_seats = request.get_json()
    else:
        # parse form fields
        for key, value in request.form.items():
            # key pattern seats:EE:General (we'll support seats-EE-General)
            if key.startswith("seats-"):
                parts = key.split("-")  # seats-EE-General
                if len(parts) == 3:
                    _, branch, category = parts
                    if branch not in new_seats:
                        new_seats[branch] = {}
                    try:
                        new_seats[branch][category] = int(value)
                    except:
                        new_seats[branch][category] = int(value) if value.isdigit() else 0

    if new_seats:
        save_seat_config(new_seats)
        flash("Seat configuration updated.", "success")
    else:
        flash("No valid seat data submitted.", "warning")

    return redirect(url_for("admin_page"))


@app.route("/download_selected")
def download_selected():
    # Generate an Excel with selected students based on current seat config
    df = load_data()
    seats = load_seat_config()

    # For each branch+category, pick top N male students
    rows = []
    for branch, cat_map in seats.items():
        for category, n in cat_map.items():
            group = df[
                (df["Branch"] == branch) &
                (df["Category"] == category) &
                (df["Gender"].str.lower() == "male")
            ].copy()
            group["CPI_sort"] = pd.to_numeric(group["CPI"], errors="coerce").fillna(0.0)
            group = group.sort_values(by="CPI_sort", ascending=False)
            selected = group.head(n)
            rows.append(selected)

    if rows:
        out = pd.concat(rows, ignore_index=True)
    else:
        out = pd.DataFrame()

    out_file = "selected_students.xlsx"
    out.to_excel(out_file, index=False)
    return send_file(out_file, as_attachment=True)


@app.route("/certificate/<int:roll>")
def certificate(roll):
    df = load_data()
    seats = load_seat_config()
    res = check_eligibility(df, roll, seat_config=seats)

    if res.get("status") != "eligible":
        return "<h3>Certificate is only available for eligible students.</h3>"

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=18)
    pdf.cell(200, 10, txt="Scholarship Eligibility Certificate", ln=True, align="C")

    pdf.ln(10)
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Name: {res['name']}", ln=True)
    pdf.cell(200, 10, txt=f"Roll No: {res['roll']}", ln=True)
    pdf.cell(200, 10, txt=f"Branch: {res['branch']}", ln=True)
    pdf.cell(200, 10, txt=f"Category: {res['category']}", ln=True)
    pdf.cell(200, 10, txt=f"Rank: {res['rank']} (Top {res['total_seats']})", ln=True)
    pdf.cell(200, 10, txt="Status: Eligible for Scholarship", ln=True)

    filename = f"certificate_{roll}.pdf"
    pdf.output(filename)

    return send_file(filename, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)
