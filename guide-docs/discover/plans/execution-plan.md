# Execution Plan for Module 1

## Overview
This module implements one function body: `call_gemini()` in `gemini_client.py`. The implementation pattern uses a helper function decorated with tenacity's retry mechanism, while the main function handles timing.

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of `call_gemini(message_text, system_instruction)`

**Approach:**
- Create an internal helper function `_make_api_call()` decorated with `@retry` from tenacity
- The helper creates the Gemini client, calls `generate_content()`, and returns the response
- The main function records start time, calls the helper (which retries automatically), extracts token counts, calculates duration, and returns the dict
- If the helper exhausts retries, tenacity raises the last exception; we catch it and raise `GeminiAPIError`

**Why this structure:** Tenacity's decorator handles the retry logic cleanly, while keeping timing measurement outside the retry loop ensures we capture total duration including wait periods.

## Tests to Run

### Unit tests
`uv run pytest tests/test_module1.py` - Verifies:
- Correct API call format (model, contents, config)
- Token count extraction and mapping
- Duration measurement
- Retry behavior (1 failure → retry → success)
- Gives up after 3 attempts
- Returns reply text

The live test (`test_live_gemini_answers`) is skipped by default.

### Integration tests
1. `uv run ask.py "What is FinnacleDesk?" --as E012` - Tests the full path: CLI → handler → Gemini client → real API
2. `uv run check.py` - Runs all setup checks including calling Gemini API
3. Manual chat page test via `POST /api/chat` - Ensures the web interface path works

## What We Will NOT Do

- Modify any files other than `gemini_client.py` function body
- Change the `@traceable` decorator or any imports
- Add custom retry logic (using tenacity as specified)
- Handle conversation history (Module 1 is single-message only)
- Support images or streaming
- Create additional test files (the given tests are sufficient)
- Change library versions in `pyproject.toml`

## Implementation Order

1. Write the helper function `_make_api_call()` with `@retry` decorator
2. Implement the main `call_gemini()` body:
   - Record start time
   - Call the helper (wrapped in try/except for retry exhaustion)
   - Extract and map token counts
   - Calculate duration
   - Return the result dict
3. Run tests and verify all pass
4. Test through `ask.py` to confirm real API integration
5. Run `check.py` to verify full system health

## Risk Mitigation

**Risk:** Incorrect token field mapping  
**Mitigation:** Test explicitly checks for `input_tokens`, `output_tokens`, `total_tokens` keys

**Risk:** Timing includes only last attempt, not total  
**Mitigation:** Time measurement wraps the entire retry-decorated call

**Risk:** Retrying more or fewer than 3 times  
**Mitigation:** Test counts actual attempts made
