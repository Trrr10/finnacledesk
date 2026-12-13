# Requirement Verification Questions

## Question 1: Date comparison for the deadline check
When comparing the expense date against today's date for FIN-003, should the age calculation be:

**A. Calendar days** (expense on Nov 9, today Dec 9 = exactly 30 days old) ✓ Recommended  
B. Business days (excluding weekends)  
C. Working days (excluding weekends and holidays)  
D. Other (please describe)

**Why A:** The docstring says "30 days passes, 31 fails" and the test `test_thirty_days_old_passes()` uses Nov 9 to Dec 9, which is exactly 30 calendar days. No mention of business days in the rules.

[Answer]: A

---

## Question 2: Vendor normalization details
When comparing vendor names for duplicates, "ignoring capitals and extra spaces" means:

**A. Convert to uppercase, collapse multiple spaces to one, strip leading/trailing spaces** ✓ Recommended  
B. Convert to lowercase, collapse spaces, strip  
C. Case-insensitive only, preserve spacing  
D. Other (please describe)

**Why A:** The test shows "Cafe  Aroma " (with trailing space and double space) matching "CAFE AROMA". Both uppercase and lowercase conversions work; I recommend uppercase for consistency with the test example.

[Answer]: A

---

## Question 3: Check structure for the "checked" field
Each check's "checked" field should contain:

**A. A human-readable description of what was compared, like "₹2,600 against limit ₹2,500"** ✓ Recommended  
B. Just the values being compared, like "2600, 2500"  
C. A technical description, like "amount > meal_limit[grade]"  
D. Other (please describe)

**Why A:** The test `test_each_check_says_what_was_compared()` requires that `check["checked"]` is truthy (non-empty) and describes what was compared. `claim_decision.py` shows examples like "₹2,600 against the limit of ₹2,500", so I'll follow that pattern for consistency.

[Answer]: A

---

## Question 4: Order of rule evaluation when multiple rules fail
If a claim fails both FIN-001 (over limit) and FIN-003 (too old), the result should be:

**A. "manager_review" with decided_by "" (over limit takes precedence)** ✓ Recommended  
B. "refused" with decided_by "FIN-003" (deadline takes precedence)  
C. Return both failures in some way  
D. Other (please describe)

**Why A:** The docstring says "refused" only for FIN-003 and FIN-008 failures. It says "otherwise manager_review" for things like being over the limit. The word "otherwise" suggests over-limit is not a refusal, so when both fail, the manager_review case applies.

[Answer]: B

---

## Question 5: Duplicate check priority
The test `test_a_duplicate_wins_over_the_deadline()` shows that if BOTH duplicate and deadline rules fail:

**A. Return "refused" with decided_by "FIN-008" (duplicate wins)** ✓ Recommended  
B. Return "refused" with decided_by "FIN-003" (deadline wins)  
C. Return "manager_review"  
D. Other (please describe)

**Why A:** The test explicitly checks that when a claim is both a duplicate and past deadline, the result is `decided_by == "FIN-008"`. The docstring says the rules are checked "in this order" and to refuse duplicates with FIN-008.

[Answer]: A

---

## Question 6: Grade validation
When the employee's grade is an empty string or not in the meal_limit dictionary:

**A. Return "manager_review" with decided_by ""** ✓ Recommended  
B. Return "refused"  
C. Assume a default grade  
D. Other (please describe)

**Why A:** The test `test_no_known_limit_for_the_grade_goes_to_the_manager()` confirms that an empty grade string results in "manager_review". The docstring says "anything not clearly fine goes to manager_review, never to approved."

[Answer]: A

---

## Assumptions

1. **The three rules are checked in order:** FIN-001, then FIN-003, then FIN-008. However, refusals (FIN-003 and FIN-008) take precedence in the final decision, with FIN-008 taking precedence over FIN-003.

2. **All three checks are always run and recorded,** even if an earlier one fails. The result includes all three checks in the "checks" list, each showing what was compared and whether it passed.

3. **Date arithmetic:** The age in days is `(today - expense_date).days`. An expense exactly 30 days old passes; 31 days old fails.

4. **Vendor normalization is applied to both** the current claim's vendor and all vendors in `earlier_claims` when building the duplicate set.

5. **Empty or missing data:** If `claim["vendor"]` is empty or `claim["expense_date"]` is not a valid date string, the function should handle it gracefully (though the tests don't cover this, so I'll assume inputs are well-formed as the tests suggest).

6. **The result structure** must have exactly these keys: `{"decision": str, "decided_by": str, "checks": list[dict]}`, where each check has `{"rule_id": str, "name": str, "checked": str, "passed": bool}`.
