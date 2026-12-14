# Code Generation Plan - Module 5

## Implementation Steps

### Step 1: Implement `sign()` function
- [x] Import `hmac` and `hashlib` modules at the top of `links.py`
- [x] Encode the payload string to UTF-8 bytes
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the digest as lowercase hex with `.hexdigest()`
- [x] Return the 64-character hex string

**Why first:** This is the cryptographic foundation that `make_token()` and `check_token()` both depend on.

### Step 2: Implement `make_token()` function
- [x] Join claim_id, decision, and expires_at (as string) with dots to create payload
- [x] Call `sign(payload, key)` to get the signature
- [x] Return payload + "." + signature (four dot-separated parts)

**Why second:** Building tokens requires the working `sign()` function. This creates the data structure that `check_token()` will parse.

### Step 3: Implement `check_token()` function
- [x] Split the token on dots to get exactly 4 parts, handle exceptions
- [x] Extract claim_id, decision, expiry_str, provided_signature from parts
- [x] Validate claim_id matches regex pattern `^EXP-\d+$`
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits and convert to int
- [x] Validate provided_signature is exactly 64 lowercase hex characters
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Reconstruct payload from first three parts and compute expected_signature with `sign()`
- [x] Compare signatures using `hmac.compare_digest(provided_signature, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check if now >= expiry (inclusive), return `("expired", claim_id, decision)` if true
- [x] Otherwise return `("ok", claim_id, decision)`

**Why third:** This reverses the token creation process and enforces all security checks. Must use timing-safe comparison.

### Step 4: Implement `record_decision()` function
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: (new_status, claim_id)
- [x] Get the cursor result with `cursor = conn.execute(...)`
- [x] Check `cursor.rowcount` to determine if a row was updated
- [x] Return `True` if rowcount == 1, `False` if rowcount == 0
- [x] Do NOT call `conn.commit()` - let the caller manage the transaction

**Why fourth:** This is independent of the token functions but requires the database connection. The guarded UPDATE is atomic.

## Verification Checklist

After implementing all four functions:

- [x] Run `uv run pytest tests/test_module5.py -v` and verify all 12 tests pass
- [x] Run `uv run pytest` and verify no regressions in earlier modules
- [x] Run `uv run check.py` and verify all checks pass
- [x] Manual test: `uv run approvals.py list` shows waiting claim with links
- [x] Manual test: `uv run approvals.py decide "<approve_link>"` records decision
- [x] Manual test: Running decide again shows "already recorded"

## Critical Implementation Rules

✅ **Use `hmac.compare_digest()` for signature comparison** - never use `==` operator (timing attack prevention)

✅ **One guarded UPDATE with WHERE clause** - no separate read then write (race condition prevention)

✅ **No commit in `record_decision()`** - caller owns transaction (transaction boundary control)

✅ **Return empty strings for invalid tokens** - as specified in docstring (API contract)

✅ **Check expiry with >=** - "at or after" means inclusive boundary (correctness)
