# Execution Plan: Module 4 - Claim Decision

## Files to Change

### 1. `claim_rules.py` (modify)
Replace the `NotImplementedError` in `decide_claim()` with the implementation of the three rules:
- Helper function to normalize vendor names (uppercase, collapse/strip spaces)
- Build a set of (normalized_vendor, date) pairs from `earlier_claims`
- Run all three checks (FIN-001, FIN-003, FIN-008) and collect results
- Apply decision logic based on which checks passed/failed
- Return the result dictionary with decision, decided_by, and checks

**Why only this file:** The contract says "Change only `claim_rules.py`". All other files are given and working. `claim_decision.py` already knows how to call `decide_claim()` and add the desk's guardrails.

## Tests to Write

No new test files required. The module provides `tests/test_module4.py` (locked, 11 tests), which covers:
- Each rule individually (limit, deadline, duplicate)
- Edge cases (exactly at limit, 30 vs 31 days, vendor normalization)
- Decision logic (approval, refusal, manager review)
- Priority (duplicate wins over deadline)

If time permits and useful, I could add extra tests in a new file like `tests/test_module4_extra.py` for:
- Multiple earlier claims from different vendors
- Edge cases in vendor normalization (punctuation, unicode)
- Empty vendor strings

**But the locked tests are sufficient** for the requirements.

## Tests to Run

1. **Module tests:** `uv run pytest tests/test_module4.py` - all 11 tests must pass
2. **Regression tests:** `uv run pytest` - all earlier modules' tests still pass
3. **Code quality:** `uv run check.py` - type hints, style, no errors
4. **End-to-end:** 
   - `uv run ask.py --receipt receipts/RC-14.png --as E012` (reads receipt)
   - `uv run ask.py "Yes, file it" --as E012` (files it, should approve with AUTO-001)

## What We Will Not Do

- Change any given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py`)
- Add new dependencies or imports beyond what's already in `claim_rules.py` (datetime.date is already imported)
- Add configuration files or data files
- Implement features beyond the three rules (logging, metrics, audit trails - those belong in `claim_decision.py` if needed)
- Add AI calls, database queries, or file I/O inside `decide_claim()`

## Work Units

**Unit 1: Implement `decide_claim()` in `claim_rules.py`**
- One function implementation with helper for vendor normalization
- Estimated: 30-40 lines of code
- Verification: `uv run pytest tests/test_module4.py` passes, `uv run check.py` passes
