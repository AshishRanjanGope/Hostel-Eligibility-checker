import pandas as pd
import json
import os

# By default we will load seat config from seat_config.json
SEAT_CONFIG_FILE = "seat_config.json"


def load_seat_config():
    if os.path.exists(SEAT_CONFIG_FILE):
        with open(SEAT_CONFIG_FILE, "r") as f:
            return json.load(f)
    else:
        # default config
        return {"EE": {"Open": 6, "OBC-NCL": 4, "SC": 2, "ST": 5}}


def check_eligibility(df, roll, seat_config=None):
    """
    New eligibility logic:
      - Only male students considered
      - Seat limits per Branch+Category: top N by CPI are eligible
      - Returns a dict with status and helpful fields

    Parameters:
      df: pandas DataFrame with columns RollNo, Name, Branch, Category, Gender, CPI
      roll: roll number to check
      seat_config: optional dict override for seat limits
    """
    try:
        roll = int(roll)
    except Exception:
        return {"status": "not_found"}

    if seat_config is None:
        seat_config = load_seat_config()

    # find student
    srow = df[df["RollNo"] == roll]
    if srow.empty:
        return {"status": "not_found"}

    student = srow.iloc[0]
    name = student.get("Name", "")
    branch = student.get("Branch", "")
    category = student.get("Category", "")
    gender = str(student.get("Gender", "")).strip()
    try:
        cpi = float(student.get("CPI", 0))
    except:
        cpi = 0.0

    # gender check
    if gender.lower() != "male":
        return {
            "status": "not_eligible_gender",
            "name": name,
            "roll": roll,
            "branch": branch,
            "category": category,
            "cpi": cpi
        }

    # check seat config
    if branch not in seat_config or category not in seat_config[branch]:
        return {"status": "no_seat_defined", "name": name, "roll": roll, "branch": branch, "category": category}

    total_seats = int(seat_config[branch][category])

    # filter group
    group = df[
        (df["Branch"] == branch) &
        (df["Category"] == category) &
        (df["Gender"].str.lower() == "male")
    ].copy()

    group["CPI_sort"] = pd.to_numeric(group["CPI"], errors="coerce").fillna(0.0)
    group = group.sort_values(by="CPI_sort", ascending=False).reset_index(drop=True)

    matches = group.index[group["RollNo"] == roll].tolist()
    if not matches:
        return {"status": "not_found_in_group", "name": name, "roll": roll}

    rank = matches[0] + 1

    if rank <= total_seats:
        return {
            "status": "eligible",
            "name": name,
            "roll": roll,
            "branch": branch,
            "category": category,
            "cpi": cpi,
            "rank": rank,
            "total_seats": total_seats
        }
    else:
        wait = rank - total_seats
        return {
            "status": "waitlist",
            "name": name,
            "roll": roll,
            "branch": branch,
            "category": category,
            "cpi": cpi,
            "rank": rank,
            "total_seats": total_seats,
            "wait": wait
        }
