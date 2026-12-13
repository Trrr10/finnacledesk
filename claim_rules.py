"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date, datetime


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: uppercase, collapse multiple spaces to one, strip leading/trailing."""
    return " ".join(vendor.split()).upper()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Parse claim data
    expense_date = datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()
    amount = claim["amount"]
    grade = claim["grade"]
    vendor = claim["vendor"]
    
    # Step 3: Build duplicate detection set
    earlier_set = {
        (_normalize_vendor(earlier["vendor"]), earlier["expense_date"])
        for earlier in earlier_claims
    }
    
    # Step 4: FIN-001 check (Meal limit)
    meal_limits = rules["meal_limit"]
    limit = meal_limits.get(grade)
    
    if limit is not None:
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"no limit found for grade '{grade}'"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal expense limit",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 5: FIN-003 check (Deadline)
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Submission deadline",
        "checked": f"{age_days} days old (expense {expense_date}, today {today}), limit {max_age_days} days",
        "passed": fin003_passed
    }
    
    # Step 6: FIN-008 check (Duplicate)
    norm_vendor = _normalize_vendor(vendor)
    is_duplicate = (norm_vendor, claim["expense_date"]) in earlier_set
    fin008_passed = not is_duplicate
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate check",
        "checked": f"vendor '{vendor}' on {claim['expense_date']} against {len(earlier_claims)} earlier claims",
        "passed": fin008_passed
    }
    
    # Step 7: Collect all checks
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Step 8: Apply decision logic (priority: FIN-008 > FIN-003 > all pass > FIN-001)
    if not fin008_passed:
        # Duplicate found
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    elif not fin003_passed:
        # Past deadline
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    elif fin001_passed and fin003_passed and fin008_passed:
        # All three rules pass
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
    else:
        # FIN-001 failed (over limit or no limit known)
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
