# Execution Plan - Module 5

## Files to Change

### 1. `links.py` (modify)
Fill in four functions:
- `sign()`: Create HMAC-SHA256 signature using `hmac.new()` and `hashlib.sha256`
- `make_token()`: Join claim_id, decision, expiry with dots, then append signature
- `check_token()`: Parse token, validate form with regex, verify signature timing-safely, check expiry
- `record_decision()`: Execute guarded UPDATE with WHERE clause, return bool based on rowcount

**Why this order:** Each function builds on the previous. `sign()` is the foundation, `make_token()` uses it, `check_token()` reverses the process, and `record_decision()` is independent but needs the validated inputs from `check_token()`.

## Tests to Write

No new test files needed. The locked tests in `tests/test_module5.py` already provide complete coverage:
- Signature correctness and uniqueness (3 tests)
- Token creation and validation (3 tests)  
- Invalid/expired token rejection (3 tests)
- Atomic decision recording (3 tests)

**Verification approach:**
1. Run `uv run pytest tests/test_module5.py` after implementation
2. Run `uv run pytest` to ensure no regressions
3. Manual integration test with `uv run approvals.py list` and `decide`
4. Security check with `uv run check.py`

## What We Will NOT Do

- ❌ Change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (given files)
- ❌ Add error logging inside `links.py` functions (keep them pure)
- ❌ Create new database tables or modify the schema
- ❌ Add web UI changes or new endpoints
- ❌ Implement key rotation or multiple keys
- ❌ Add token revocation or blacklisting
- ❌ Create additional convenience functions beyond the four required

**Rationale:** The module scope is tightly defined—fill in four functions in `links.py` only. The given files already handle key management, web pages, and transaction control. Any additional features belong in future modules.
