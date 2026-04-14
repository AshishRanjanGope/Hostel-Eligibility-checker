import pandas as pd

def check_eligibility(df, roll, seat_config=None, hostel_type="boys"):
    """
    Hybrid Logic:
    1. Robustness: Works with 'RollNo' or 'Roll No'.
    2. Logic: Open seats filled first, then Category seats.
    3. Fix: Ignores 'Filename' columns when looking for Name.
    """
    # ---------------- 1. SETUP & CLEANING ----------------
    if df.empty:
        return {"status": "not_found"}

    # Standardize Column Names
    df.columns = df.columns.str.strip()
    
    # --- SMARTER COLUMN DETECTION ---
    
    # Helper to find column case-insensitively
    def get_col(candidates):
        for cand in candidates:
            match = next((c for c in df.columns if c.lower() == cand.lower()), None)
            if match: return match
        return None

    # Helper to find column by substring (but ignoring bad words)
    def get_col_fuzzy(keyword, exclude=[]):
        for c in df.columns:
            cl = c.lower()
            if keyword in cl and not any(bad in cl for bad in exclude):
                return c
        return None

    # 1. Find ROLL (Exact then Fuzzy)
    roll_col = get_col(["RollNo", "Roll No", "Roll_No", "Roll Number"]) or get_col_fuzzy("roll")
    
    # 2. Find NAME (Strictly avoid 'file', 'father', 'mother')
    # First try exact common names
    name_col = get_col(["Name", "Student Name", "Student_Name", "Candidate Name"])
    # If not found, try fuzzy search but ban "file"
    if not name_col:
        name_col = get_col_fuzzy("name", exclude=["file", "doc", "father", "mother", "college", "school"])
    
    # 3. Find other columns
    cpi_col = get_col_fuzzy("cpi") or get_col_fuzzy("cgpa") or get_col_fuzzy("sgpa")
    branch_col = get_col_fuzzy("branch") or get_col_fuzzy("dept") or "Branch"
    cat_col = get_col_fuzzy("cat") or "Category" # matches Category, Caste, Cat
    gender_col = get_col_fuzzy("gen") or get_col_fuzzy("sex") or "Gender"

    # Map them
    col_map = {
        "roll": roll_col,
        "name": name_col or "Name", # Fallback to "Name" if nothing found
        "cpi": cpi_col,
        "branch": branch_col,
        "category": cat_col,
        "gender": gender_col
    }

    # CRITICAL CHECK: If Roll or CPI columns are missing, we can't proceed
    if not col_map["roll"] or not col_map["cpi"]:
        return {"status": "error", "message": f"Excel mismatch. Found: {list(df.columns)}"}

    # ---------------- 2. PREPARE DATA ----------------
    
    # Clean Inputs
    try:
        search_roll = str(int(roll)).strip() 
    except:
        search_roll = str(roll).strip()

    # Create Normalized Helper Columns
    df["_roll"] = df[col_map["roll"]].astype(str).str.strip()
    df["_name"] = df[col_map["name"]].astype(str).str.strip()
    df["_cpi"] = pd.to_numeric(df[col_map["cpi"]], errors='coerce').fillna(0.0)
    df["_gender"] = df[col_map["gender"]].astype(str).str.strip().str.lower()
    df["_branch"] = df[col_map["branch"]].astype(str).str.strip()
    df["_category"] = df[col_map["category"]].astype(str).str.strip()

    # ---------------- 3. FIND STUDENT ----------------
    student_row = df[df["_roll"] == search_roll]
    
    if student_row.empty:
        return {"status": "not_found"}

    student = student_row.iloc[0]
    
    # Extract details for the result card
    s_name = student[col_map["name"]] # <--- This will now be correct
    s_branch = student["_branch"]
    s_category = student["_category"]
    s_cpi = student["_cpi"]
    s_gender = student["_gender"]

    # Gender Check
    target_gender = "female" if hostel_type == "girls" else "male"
    if s_gender != target_gender:
        return {
            "status": "not_eligible_gender", 
            "name": s_name, "roll": search_roll, 
            "branch": s_branch, "category": s_category, "cpi": s_cpi,
            "required_gender": target_gender
        }

    # Seat Config Check
    if not seat_config or s_branch not in seat_config:
        return {
            "status": "no_seat_defined", 
            "name": s_name, "roll": search_roll, 
            "branch": s_branch, "category": s_category, "cpi": s_cpi
        }

    branch_seats = seat_config[s_branch]
    total_open_seats = int(branch_seats.get("Open", branch_seats.get("General", 0)))
    total_cat_seats = int(branch_seats.get(s_category, 0))

    # ---------------- 4. ALLOCATION LOGIC (Two-Pass) ----------------
    
    # Merit List (Filtered by gender, Sorted by CPI)
    merit_list = df[
        (df["_branch"] == s_branch) & 
        (df["_gender"] == target_gender)
    ].sort_values(by="_cpi", ascending=False).reset_index(drop=True)

    def get_higher_cpi_students(pool_df):
        df_higher = pool_df[pool_df["_cpi"] >= s_cpi]
        students = []
        for _, row in df_higher.iterrows():
            students.append({
                "name": row["_name"],
                "roll": row["_roll"],
                "cpi": float(row["_cpi"]),
                "category": row["_category"]
            })
        return students

    category_higher_cpi_students = None
    category_overall_rank = None
    if hostel_type == "boys" and s_category.lower() not in ["general", "open"]:
        pool = merit_list[merit_list["_category"] == s_category].copy().reset_index(drop=True)
        if search_roll in pool["_roll"].values:
            category_overall_rank = int(pool[pool["_roll"] == search_roll].index[0] + 1)
        category_higher_cpi_students = get_higher_cpi_students(pool)

    if hostel_type == "girls":
        open_winners = merit_list.head(total_open_seats)
        if search_roll in open_winners["_roll"].values:
            rank = open_winners[open_winners["_roll"] == search_roll].index[0] + 1
            return {
                "status": "eligible",
                "name": s_name,
                "roll": search_roll,
                "branch": s_branch,
                "category": "Open",
                "cpi": s_cpi,
                "rank": int(rank),
                "total_seats": total_open_seats,
                "hostel_type": hostel_type,
                "gender": s_gender,
                "higher_cpi_students": get_higher_cpi_students(merit_list)
            }
        else:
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
                "wait": int(wait),
                "hostel_type": hostel_type,
                "gender": s_gender,
                "higher_cpi_students": get_higher_cpi_students(merit_list)
            }

    # PASS 1: OPEN SEATS (Boys)
    open_winners = merit_list.head(total_open_seats)

    if search_roll in open_winners["_roll"].values:
        rank = open_winners[open_winners["_roll"] == search_roll].index[0] + 1
        return {
            "status": "eligible",
            "name": s_name,
            "roll": search_roll,
            "branch": s_branch,
            "category": "Open",
            "cpi": s_cpi,
            "rank": int(rank),
            "total_seats": total_open_seats,
            "hostel_type": hostel_type,
            "gender": s_gender,
            "higher_cpi_students": get_higher_cpi_students(merit_list),
            "category_higher_cpi_students": category_higher_cpi_students,
            "category_overall_rank": category_overall_rank
        }

    # PASS 2: CATEGORY SEATS
    if s_category.lower() in ["general", "open"]:
        # Waitlist for Open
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
            "wait": int(wait),
            "hostel_type": hostel_type,
            "gender": s_gender,
            "higher_cpi_students": get_higher_cpi_students(merit_list),
            "category_higher_cpi_students": category_higher_cpi_students,
            "category_overall_rank": category_overall_rank
        }
    else:
        # Reserved Category Logic
        remaining = merit_list[~merit_list["_roll"].isin(open_winners["_roll"])]
        category_pool = remaining[remaining["_category"] == s_category].copy()
        category_pool = category_pool.sort_values(by="_cpi", ascending=False).reset_index(drop=True)

        if search_roll in category_pool["_roll"].values:
            cat_rank = category_pool[category_pool["_roll"] == search_roll].index[0] + 1
            
            if cat_rank <= total_cat_seats:
                return {
                    "status": "eligible",
                    "name": s_name,
                    "roll": search_roll,
                    "branch": s_branch,
                    "category": s_category,
                    "cpi": s_cpi,
                    "rank": int(cat_rank),
                    "total_seats": total_cat_seats,
                    "hostel_type": hostel_type,
                    "gender": s_gender,
                    "higher_cpi_students": get_higher_cpi_students(merit_list),
                    "category_higher_cpi_students": category_higher_cpi_students,
                    "category_overall_rank": category_overall_rank
                }
            else:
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
                    "wait": int(wait),
                    "hostel_type": hostel_type,
                    "gender": s_gender,
                    "higher_cpi_students": get_higher_cpi_students(merit_list),
                    "category_higher_cpi_students": category_higher_cpi_students,
                    "category_overall_rank": category_overall_rank
                }
        else:
            return {"status": "not_found"}