import pandas as pd

def check_eligibility(df, roll, seat_config=None):
    """
    Hybrid Logic:
    1. Robustness: Works with 'RollNo' or 'Roll No'.
    2. Logic: Open seats filled first, then Category seats.
    """
    # ---------------- 1. SETUP & CLEANING ----------------
    if df.empty:
        return {"status": "not_found"}

    # Standardize Column Names (Handle "RollNo" vs "Roll No")
    df.columns = df.columns.str.strip()
    
    # Map typical column names to a standard internal name
    col_map = {
        "roll": next((c for c in df.columns if c.lower() in ["rollno", "roll no", "roll_no", "roll"]), None),
        "name": next((c for c in df.columns if "name" in c.lower()), "Name"),
        "branch": next((c for c in df.columns if "branch" in c.lower()), "Branch"),
        "category": next((c for c in df.columns if "cat" in c.lower()), "Category"),
        "gender": next((c for c in df.columns if "gen" in c.lower() or "sex" in c.lower()), "Gender"),
        "cpi": next((c for c in df.columns if "cpi" in c.lower() or "cgpa" in c.lower()), "CPI")
    }

    # If essential columns missing, fallback to old behavior (return not found)
    if not col_map["roll"] or not col_map["cpi"]:
        return {"status": "error", "message": "Excel columns mismatch (Need RollNo, CPI)"}

    # Clean Inputs
    try:
        # Convert search roll to string for comparison
        search_roll = str(int(roll)).strip() 
    except:
        search_roll = str(roll).strip()

    # Create Normalized Helper Columns
    df["_roll"] = df[col_map["roll"]].astype(str).str.strip()
    df["_cpi"] = pd.to_numeric(df[col_map["cpi"]], errors='coerce').fillna(0.0)
    df["_gender"] = df[col_map["gender"]].astype(str).str.strip().str.lower()
    df["_branch"] = df[col_map["branch"]].astype(str).str.strip()
    df["_category"] = df[col_map["category"]].astype(str).str.strip()

    # ---------------- 2. FIND STUDENT ----------------
    student_row = df[df["_roll"] == search_roll]
    
    if student_row.empty:
        return {"status": "not_found"}

    student = student_row.iloc[0]
    
    # Extract details for the result card
    s_name = student[col_map["name"]]
    s_branch = student["_branch"]
    s_category = student["_category"] # e.g. "GEN-EWS"
    s_cpi = student["_cpi"]
    s_gender = student["_gender"]

    # Gender Check
    if s_gender != "male":
        return {
            "status": "not_eligible_gender", 
            "name": s_name, 
            "roll": search_roll, 
            "branch": s_branch, 
            "category": s_category, 
            "cpi": s_cpi
        }

    # Seat Config Check
    if not seat_config or s_branch not in seat_config:
        return {
            "status": "no_seat_defined", 
            "name": s_name, 
            "roll": search_roll, 
            "branch": s_branch, 
            "category": s_category, 
            "cpi": s_cpi
        }

    branch_seats = seat_config[s_branch]
    # Handle "General" vs "Open" naming mismatch
    total_open_seats = int(branch_seats.get("Open", branch_seats.get("General", 0)))
    total_cat_seats = int(branch_seats.get(s_category, 0))

    # ---------------- 3. TWO-PASS ALLOCATION LOGIC ----------------
    
    # Get all male students in this branch sorted by CPI (Merit List)
    merit_list = df[
        (df["_branch"] == s_branch) & 
        (df["_gender"] == "male")
    ].sort_values(by="_cpi", ascending=False).reset_index(drop=True)

    # --- PASS 1: OPEN SEATS ---
    # Top N students get Open seats regardless of category
    open_winners = merit_list.head(total_open_seats)
    
    if search_roll in open_winners["_roll"].values:
        # User got an Open Seat
        rank = open_winners[open_winners["_roll"] == search_roll].index[0] + 1
        return {
            "status": "eligible",
            "name": s_name,
            "roll": search_roll,
            "branch": s_branch,
            "category": "Open", # Allocated as Open
            "cpi": s_cpi,
            "rank": int(rank),
            "total_seats": total_open_seats
        }

    # --- PASS 2: CATEGORY SEATS ---
    # If student is General/Open, they have no other pool to check -> Waitlisted
    if s_category.lower() in ["general", "open"]:
        my_overall_rank = merit_list[merit_list["_roll"] == search_roll].index[0] + 1
        wait = my_overall_rank - total_open_seats
        return {
            "status": "waitlist",
            "name": s_name,
            "roll": search_roll,
            "branch": s_branch,
            "category": "Open",
            "cpi": s_cpi,
            "rank": int(my_overall_rank),
            "total_seats": total_open_seats,
            "wait": int(wait)
        }

    # If Reserved Category (EWS, OBC, SC, ST)
    else:
        # Remove students who already won Open seats
        remaining_students = merit_list[~merit_list["_roll"].isin(open_winners["_roll"])]
        
        # Filter for ONLY this category
        category_pool = remaining_students[remaining_students["_category"] == s_category].copy()
        
        # Sort again by CPI (just to be safe)
        category_pool = category_pool.sort_values(by="_cpi", ascending=False).reset_index(drop=True)

        if search_roll in category_pool["_roll"].values:
            # Rank within the Category Pool
            cat_rank = category_pool[category_pool["_roll"] == search_roll].index[0] + 1
            
            if cat_rank <= total_cat_seats:
                # Won Category Seat
                return {
                    "status": "eligible",
                    "name": s_name,
                    "roll": search_roll,
                    "branch": s_branch,
                    "category": s_category,
                    "cpi": s_cpi,
                    "rank": int(cat_rank),
                    "total_seats": total_cat_seats
                }
            else:
                # Waitlisted for Category Seat
                wait = cat_rank - total_cat_seats
                return {
                    "status": "waitlist",
                    "name": s_name,
                    "roll": search_roll,
                    "branch": s_branch,
                    "category": s_category,
                    "cpi": s_cpi,
                    "rank": int(cat_rank),
                    "total_seats": total_cat_seats,
                    "wait": int(wait)
                }
        else:
            # This happens if data is inconsistent
            return {"status": "not_found"}