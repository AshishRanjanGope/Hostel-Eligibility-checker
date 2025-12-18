import pandas as pd

def check_eligibility(df, roll_no, seat_config=None):
    """
    Two-Pass Allocation System:
    Pass 1: "Open" seats are filled by the top CPI students regardless of category.
    Pass 2: Remaining students fight for their specific Category seats.
    """
    if df.empty:
        return {"status": "error", "message": "Database empty"}
    
    # ---------------- 1. STANDARDIZE DATA ----------------
    # Clean column names
    df.columns = df.columns.str.strip()
    
    # Ensure columns exist
    req_cols = ["Roll No", "Name", "Gender", "Branch", "Category", "CPI"]
    for col in req_cols:
        if col not in df.columns:
            return {"status": "error", "message": f"Missing column: {col}"}

    # Normalize inputs
    roll_no = str(roll_no).strip()
    df["Roll No"] = df["Roll No"].astype(str).str.strip()
    df["Category"] = df["Category"].str.strip()  # Keep original case for display
    df["Gender"] = df["Gender"].str.strip().str.lower()
    
    # Convert CPI to numeric (handle errors)
    df["CPI_Num"] = pd.to_numeric(df["CPI"], errors='coerce').fillna(0.0)

    # ---------------- 2. FIND STUDENT ----------------
    student = df[df["Roll No"] == roll_no]
    
    if student.empty:
        return {"status": "not_found"}
    
    student = student.iloc[0]
    
    # Extract Student Details
    s_name = student["Name"]
    s_gender = student["Gender"]
    s_branch = student["Branch"]
    s_category = student["Category"] # e.g., "GEN-EWS", "OBC-NCL"
    s_cpi = student["CPI_Num"]

    # --- Gender Check ---
    if s_gender != "male":
        return {
            "status": "not_eligible_gender",
            "name": s_name,
            "roll": roll_no,
            "branch": s_branch,
            "category": s_category,
            "cpi": s_cpi
        }

    # --- Config Check ---
    if not seat_config or s_branch not in seat_config:
        return {"status": "no_seat_defined", "branch": s_branch, "category": s_category}

    branch_seats = seat_config[s_branch]
    
    # Handle "General" vs "Open" naming mismatch
    # If student is "General", they fight for "Open" seats.
    # If seat_config uses "Open", we map "General" to it conceptually, 
    # but strictly speaking, "General" isn't a reserved category.
    
    # Get Seat Counts
    total_open_seats = int(branch_seats.get("Open", 0))
    total_category_seats = int(branch_seats.get(s_category, 0))

    # ---------------- 3. ALLOCATION LOGIC ----------------
    
    # Get ALL Male students in this branch
    all_students = df[
        (df["Branch"] == s_branch) & 
        (df["Gender"] == "male")
    ].copy()
    
    # SORT BY MERIT (CPI Descending)
    all_students = all_students.sort_values(by="CPI_Num", ascending=False).reset_index(drop=True)
    
    # --- PASS 1: OPEN SEAT ALLOCATION ---
    # The top N students get Open seats, regardless of category
    open_winners = all_students.head(total_open_seats)
    
    # Check if our student is in the Open Winner list
    is_in_open = roll_no in open_winners["Roll No"].values
    
    if is_in_open:
        # Calculate Rank (1-based index in the master list)
        my_rank = open_winners[open_winners["Roll No"] == roll_no].index[0] + 1
        return {
            "status": "eligible",
            "name": s_name,
            "roll": roll_no,
            "branch": s_branch,
            "category": "Open", # Allocated as Open
            "cpi": s_cpi,
            "rank": int(my_rank),
            "total_seats": total_open_seats
        }

    # --- PASS 2: RESERVED CATEGORY ALLOCATION ---
    # If student didn't get Open, and is "General/Open", they are out (Waitlisted for Open)
    if s_category in ["General", "Open"]:
        # Waitlist for Open Seat
        # Find position in the entire list
        my_overall_index = all_students[all_students["Roll No"] == roll_no].index[0]
        my_rank = my_overall_index + 1
        wait = my_rank - total_open_seats
        
        return {
            "status": "waitlist",
            "name": s_name,
            "roll": roll_no,
            "branch": s_branch,
            "category": "Open",
            "cpi": s_cpi,
            "rank": int(my_rank),
            "total_seats": total_open_seats,
            "wait": int(wait)
        }

    # If student is Reserved (GEN-EWS, OBC, SC, ST), they check Category List
    else:
        # 1. Remove students who already got Open seats
        open_winner_ids = open_winners["Roll No"].tolist()
        remaining_students = all_students[~all_students["Roll No"].isin(open_winner_ids)]
        
        # 2. Filter for THIS specific category only
        category_pool = remaining_students[remaining_students["Category"] == s_category].copy()
        
        # 3. Sort again (Just to be safe, though already sorted)
        category_pool = category_pool.sort_values(by="CPI_Num", ascending=False).reset_index(drop=True)
        
        # 4. Check if student is in this pool
        if roll_no in category_pool["Roll No"].values:
            # Get Rank within Category (1-based)
            my_cat_rank = category_pool[category_pool["Roll No"] == roll_no].index[0] + 1
            
            if my_cat_rank <= total_category_seats:
                # ELIGIBLE via Category
                return {
                    "status": "eligible",
                    "name": s_name,
                    "roll": roll_no,
                    "branch": s_branch,
                    "category": s_category, # Allocated as Category
                    "cpi": s_cpi,
                    "rank": int(my_cat_rank),
                    "total_seats": total_category_seats
                }
            else:
                # WAITLISTED for Category
                wait = my_cat_rank - total_category_seats
                return {
                    "status": "waitlist",
                    "name": s_name,
                    "roll": roll_no,
                    "branch": s_branch,
                    "category": s_category,
                    "cpi": s_cpi,
                    "rank": int(my_cat_rank),
                    "total_seats": total_category_seats,
                    "wait": int(wait)
                }
        else:
            # Fallback (Should not happen unless data issue)
            return {"status": "not_found"}