# Requirements - Module 5: Signed Approval Links

## Goal
Enable managers to approve or reject expense claims through tamper-proof links. Each link carries a cryptographic signature that prevents forgery, and the system enforces "first click wins" so that only the first decision is recorded, even if multiple requests arrive simultaneously.

## Functional Requirements

### FR1: Generate cryptographic signatures
**Requirement:** Create HMAC-SHA256 signatures for link payloads using a secret key.
- Input: payload string and secret key (bytes)
- Output: 64 lowercase hexadecimal characters
- Algorithm: HMAC-SHA256 over UTF-8-encoded payload
- **Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature format and that different inputs/keys produce different signatures.

### FR2: Build signed tokens
**Requirement:** Construct tokens in the format `claim_id.decision.expiry.signature`.
- Parts: claim ID (e.g., EXP-0035), decision (approve/reject), expiry (Unix timestamp), signature
- The signature covers only the first three parts joined by dots
- **Test:** `test_a_good_link_works()` verifies the token structure and validates it successfully.

### FR3: Validate token integrity
**Requirement:** Check tokens for correct form, valid signature, and expiry status.
- Validate claim ID matches pattern `EXP-\d+`
- Validate decision is exactly "approve" or "reject"
- Validate expiry is numeric digits (1-12 characters)
- Validate signature is 64 lowercase hex characters
- Compare signatures using `hmac.compare_digest()` (timing-safe)
- Return `("ok", claim_id, decision)` for valid tokens
- Return `("expired", claim_id, decision)` when now ≥ expiry (inclusive boundary)
- Return `("invalid", "", "")` for any form or signature error
- **Test:** `test_a_changed_letter_is_refused()`, `test_a_link_signed_with_another_key_is_refused()`, `test_a_badly_formed_token_is_refused()`, and `test_an_expired_link_is_refused()` verify rejection cases.

### FR4: Record decision atomically
**Requirement:** Update claim status only if it's still waiting for manager review.
- Execute one UPDATE statement: `SET status=?, decided_by='manager' WHERE claim_id=? AND status='manager_review'`
- Return `True` if rowcount is 1 (first click), `False` if 0 (already decided)
- Never commit; the caller manages the transaction
- **Test:** `test_the_first_click_records_the_decision()`, `test_a_second_click_changes_nothing()`, and `test_a_claim_that_is_not_waiting_is_never_changed()` verify the guarded update behavior.

## Guardrails

### G1: No signature forgery
**What must never happen:** An attacker alters any part of a token and gets it accepted.
**How code enforces it:** Every token validation recomputes the HMAC-SHA256 signature using the secret key and compares it with `hmac.compare_digest()`. Changing a single character (claim ID, decision, expiry, or signature itself) causes the check to fail and return "invalid". The timing-safe comparison prevents attackers from learning partial signature matches through timing analysis.

### G2: No race conditions in decisions
**What must never happen:** Two simultaneous clicks both record their decisions, causing the second to overwrite the first.
**How code enforces it:** `record_decision()` uses a single guarded UPDATE with `WHERE status='manager_review'`. The database row lock ensures only one click can match this condition. The rowcount (0 or 1) tells us definitively whether this was the first click. No separate read-then-write means no window for a race.

### G3: No key exposure
**What must never happen:** The secret key appears in logs, error messages, or committed files.
**How code enforces it:** The key is passed as a parameter, never logged or printed. `approvals.py` loads it from `data/approval.key`, which is already in `.gitignore`. The functions in `links.py` receive the key but never expose it in return values or exceptions.

## Testing Strategy

**Unit tests** (`tests/test_module5.py`): All twelve locked tests must pass, covering signature generation, token creation, validation (form/signature/expiry), and atomic decision recording.

**Integration tests via terminal**:
- `uv run approvals.py list` shows waiting claims with valid links
- `uv run approvals.py decide "<link>"` records the first decision and rejects subsequent attempts

**Security test**: `uv run check.py` verifies no keys leaked into the codebase.

**Regression test**: `uv run pytest` ensures earlier modules still pass.
