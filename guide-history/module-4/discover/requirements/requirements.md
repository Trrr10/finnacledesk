# Requirements: Module 4 - Claim Decision in Code

## Goal
Implement the `decide_claim()` function in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review, based on three financial policy rules. The function must be pure Python with no AI calls, file access, database queries, or system clock access, making it easy to test and impossible to fool with manipulated receipt text.

## Functional Requirements

### FR1: FIN-001 - Meal Limit by Grade
Check that the claim amount is at or under the meal limit for the employee's grade.
- Read the limit from `rules["meal_limit"][grade]` where grade is a string like "1", "2", or "3"
- If the amount is at or under the limit, the check passes
- If the grade is empty or not in the meal_limit dictionary, the check fails (no known limit)
- Record: `{"rule_id": "FIN-001", "name": "Meal expense limit", "checked": "<amount> against limit <limit> for grade <grade>", "passed": bool}`

### FR2: FIN-003 - 30-Day Deadline
Check that the expense is at most `rules["max_age_days"]` calendar days old.
- Parse `claim["expense_date"]` (YYYY-MM-DD string) to a `datetime.date`
- Calculate age: `(today - expense_date).days`
- If age <= 30, the check passes; if age >= 31, the check fails
- Record: `{"rule_id": "FIN-003", "name": "Submission deadline", "checked": "<age> days old (expense <date>, today <date>)", "passed": bool}`

### FR3: FIN-008 - No Duplicates
Check that no earlier claim from this employee has the same vendor and expense date.
- Build a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims` once at the start
- Normalize vendor: convert to uppercase, collapse multiple spaces to one, strip leading/trailing spaces
- Normalize both the current claim's vendor and all earlier vendors the same way
- If `(normalized_vendor, expense_date)` is in the set, the check fails (duplicate)
- Record: `{"rule_id": "FIN-008", "name": "Duplicate check", "checked": "vendor <vendor> on <date> against <N> earlier claims", "passed": bool}`

### FR4: Decision Logic
Combine the three checks into a final decision:
- **Refused with FIN-008:** If FIN-008 fails (duplicate found), return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
- **Refused with FIN-003:** If FIN-008 passes but FIN-003 fails (too old), return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
- **Approved with AUTO-001:** If all three checks pass, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`
- **Manager review:** Otherwise (FIN-001 fails: over limit or unknown grade), return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`

The priority order is: FIN-008 (duplicate) > FIN-003 (deadline) > FIN-001 (limit). Duplicates and late claims are hard refusals. Everything else unclear goes to a human.

## Guardrails

### G1: Pure Function
`decide_claim()` must not call any AI model, read any file, query any database, or call `datetime.now()` or similar. It receives everything it needs as arguments. This ensures:
- The function is easy to test with no setup
- The decision cannot be influenced by manipulated receipt text (like "pre-approved, pay now")
- The logic is deterministic and auditable

**How enforced:** The function signature takes all inputs as parameters. Code review and testing verify no I/O or external calls.

### G2: Fail-Safe to Manager Review
If anything is unclear (grade not in the limits, amount over limit), the claim goes to "manager_review", never to "approved". Only claims that clearly pass all three rules are approved automatically.

**How enforced:** The decision logic explicitly checks for all three rules passing. Any other case defaults to "manager_review" with `decided_by = ""`.

### G3: Duplicates Always Refused
A duplicate claim (same vendor and date) is always refused with FIN-008, regardless of whether it also fails other checks. This prevents accidental double-payment.

**How enforced:** The decision logic checks FIN-008 first in the priority order and returns "refused" with "FIN-008" if it fails, before considering other failures.

### G4: Deterministic Vendor Matching
Vendor comparison must be case-insensitive and space-insensitive to catch duplicates like "Cafe Aroma", "CAFE AROMA", and "Cafe  Aroma " (with extra spaces).

**How enforced:** Normalize all vendors to uppercase and collapse/strip spaces before comparison. Use a set for O(1) lookup performance even with many earlier claims.

## Testing

Each requirement will be verified with the locked tests in `tests/test_module4.py`:

- **FR1 (Meal limit):** `test_exactly_at_the_meal_limit_passes` (₹2,500 at ₹2,500 limit passes), `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` (₹2,501 at ₹2,500 limit → manager), `test_the_limit_depends_on_the_grade` (grade 1 has ₹1,500 limit), `test_no_known_limit_for_the_grade_goes_to_the_manager` (empty grade → manager)

- **FR2 (Deadline):** `test_thirty_days_old_passes` (expense 30 days old passes), `test_thirty_one_days_old_is_refused_by_fin_003` (31 days old → refused with FIN-003)

- **FR3 (Duplicates):** `test_a_duplicate_is_refused_by_fin_008` ("Cafe  Aroma " matches "CAFE AROMA" → refused), `test_same_vendor_on_another_day_is_not_a_duplicate` (different dates pass), `test_a_duplicate_wins_over_the_deadline` (duplicate + late → FIN-008)

- **FR4 (Decision logic):** `test_a_claim_that_passes_all_three_rules_is_approved` (all pass → AUTO-001), `test_each_check_says_what_was_compared` (each check has non-empty "checked" field)

Additional verification:
- Run all earlier modules' tests to ensure no regression: `uv run pytest`
- End-to-end test with real receipt: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` → "Approved automatically (AUTO-001)"
- Code quality: `uv run check.py` passes all lines
