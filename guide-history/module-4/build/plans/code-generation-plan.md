# Code Generation Plan: Module 4 - Claim Decision

## Steps

### Step 1: Add vendor normalization helper function
- [x] Add `_normalize_vendor(vendor: str) -> str` function above `decide_claim()`
- [x] Convert to uppercase with `.upper()`
- [x] Split into words, rejoin with single space to collapse multiples: `" ".join(vendor.split())`
- [x] This handles capitals, extra spaces, and leading/trailing spaces in one operation
- [x] Example: `"Cafe  Aroma "` → `"CAFE AROMA"`

### Step 2: Parse and validate the claim data
- [x] Parse `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date` object
- [x] Extract `claim["amount"]`, `claim["grade"]`, `claim["vendor"]` for use in checks

### Step 3: Build the duplicate detection set
- [x] Create empty set: `earlier_set = set()`
- [x] Loop through `earlier_claims`
- [x] For each earlier claim, add `(_normalize_vendor(claim["vendor"]), claim["expense_date"])` to the set
- [x] This builds the set once, making each duplicate check O(1)

### Step 4: Run FIN-001 check (Meal limit)
- [x] Try to get `limit = rules["meal_limit"].get(claim["grade"])`
- [x] If grade exists and amount <= limit: `passed = True`
- [x] Otherwise (no grade, or over limit): `passed = False`
- [x] Build check dict: `{"rule_id": "FIN-001", "name": "Meal expense limit", "checked": "₹<amount> against limit ₹<limit> for grade <grade>", "passed": bool}`
- [x] Handle case where grade not found: `checked` should say "no limit found for grade '<grade>'"`

### Step 5: Run FIN-003 check (Deadline)
- [x] Calculate age: `age_days = (today - expense_date).days`
- [x] Compare: `passed = (age_days <= rules["max_age_days"])`
- [x] Build check dict: `{"rule_id": "FIN-003", "name": "Submission deadline", "checked": "<age_days> days old (expense <expense_date>, today <today>), limit <max_age_days> days", "passed": bool}`

### Step 6: Run FIN-008 check (Duplicate)
- [x] Normalize current claim's vendor: `norm_vendor = _normalize_vendor(claim["vendor"])`
- [x] Check if `(norm_vendor, claim["expense_date"])` is in `earlier_set`
- [x] If in set: `passed = False` (duplicate found)
- [x] If not in set: `passed = True` (not a duplicate)
- [x] Build check dict: `{"rule_id": "FIN-008", "name": "Duplicate check", "checked": "vendor '<vendor>' on <date> against <len(earlier_claims)> earlier claims", "passed": bool}`

### Step 7: Collect all checks
- [x] Store all three checks in a list: `checks = [fin001_check, fin003_check, fin008_check]`

### Step 8: Apply decision logic
- [x] Check priority order:
  - If FIN-008 failed (duplicate): return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
  - Else if FIN-003 failed (too old): return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
  - Else if all three passed: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`
  - Else (FIN-001 failed): return `{"decision": "manager_review", "decided_by": "", "checks": checks}`

### Step 9: Remove the NotImplementedError
- [x] Delete the line `raise NotImplementedError("Module 4: fill in decide_claim()")`

### Step 10: Verify implementation
- [x] Run `uv run pytest tests/test_module4.py` - all tests must pass
- [x] Run `uv run check.py` - no errors
- [x] Review code for clarity and comments
