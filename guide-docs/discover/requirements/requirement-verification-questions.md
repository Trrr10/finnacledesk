# Requirements Verification Questions - Module 5

## Question 1: Signature algorithm details
The docstring says "HMAC-SHA256, written as 64 hexadecimal characters." Should the hex output be:
- **A) Lower-case hex (recommended)** - Consistent with the test expectations and common practice
- B) Upper-case hex
- C) Mixed case
- D) Other (please describe)

**Recommendation:** A - The test file shows `c4cc7040...` (lowercase), and the docstring specifies "64 lower-case hexadecimal characters."

**[Answer]:** A

---

## Question 2: Token validation strictness
When checking a token's form, should `check_token()` validate that:
- **A) Claim IDs match the pattern EXP-\d+ and decisions are exactly "approve" or "reject" (recommended)** - Prevents malformed tokens
- B) Only check that the token has 4 dot-separated parts
- C) Accept any claim_id and decision strings
- D) Other (please describe)

**Recommendation:** A - The docstring says "claim IDs look like EXP-0035, the decision is approve or reject," and the test uses that exact pattern.

**[Answer]:** A

---

## Question 3: Expiry boundary condition
When a token's expiry equals the current time (now == expiry), should it be:
- **A) Treated as expired (recommended)** - "at or after" means inclusive
- B) Still valid (only after is expired)
- C) Return a different status
- D) Other (please describe)

**Recommendation:** A - The docstring says "expired (now is at or after the expiry)" and the test checks `check_token(make_token(..., NOW, KEY), KEY, NOW)[0] == "expired"`.

**[Answer]:** A

---

## Question 4: Invalid token return values
For an invalid token, what should check_token() return for claim_id and decision?
- **A) Empty strings "" for both (recommended)** - Matches the docstring exactly
- B) None for both
- C) The parsed values even if invalid
- D) Other (please describe)

**Recommendation:** A - The docstring says "For 'invalid', return '' for claim_id and decision."

**[Answer]:** A

---

## Question 5: Database transaction handling
The `record_decision()` function should:
- **A) Execute one UPDATE with WHERE conditions and return based on rowcount (recommended)** - Atomic operation
- B) Read the current status first, then conditionally update
- C) Use a transaction lock before checking
- D) Other (please describe)

**Recommendation:** A - The rules say "one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first" and "Don't read the status first and then write."

**[Answer]:** A

---

## Question 6: Signature comparison method
When comparing signatures, we must use:
- **A) hmac.compare_digest() (recommended)** - Timing-safe comparison
- B) == operator (simple comparison)
- C) Custom comparison function
- D) Other (please describe)

**Recommendation:** A - The rules explicitly state "compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right."

**[Answer]:**  A

---

## Assumptions

1. **Python standard library only**: The `hmac` and `hashlib` modules are sufficient; no external crypto libraries needed.

2. **UTF-8 encoding**: The payload string is encoded to UTF-8 bytes before HMAC signing (standard practice).

3. **No logging of sensitive data**: The secret key is never logged, printed, or exposed in error messages.

4. **Token parsing**: Split on dots and validate parts before processing.

5. **Database schema**: The `claims` table has `claim_id`, `status`, and `decided_by` columns as used in `approvals.py`.

6. **Transaction management**: The calling code (`approvals.py`) handles BEGIN/COMMIT/ROLLBACK, so `record_decision()` only executes the UPDATE.
