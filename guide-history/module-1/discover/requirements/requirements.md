# Requirements for Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to reliably call Google's Gemini API with automatic retries and accurate token usage reporting for cost tracking.

## Functional Requirements

### FR1: Make the API call
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY")).models.generate_content()` with:
- `model=MODEL_NAME` (the given constant "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the call format.

### FR2: Return the response with accurate token counts
Extract and return a dict containing:
- `reply`: the response text (empty string if none)
- `usage_metadata`: a dict mapping Gemini's token count fields to standardized names:
  - `prompt_token_count` → `input_tokens`
  - `candidates_token_count` → `output_tokens`  
  - `total_token_count` → `total_tokens`
- `duration`: total seconds elapsed including any retries and wait periods

**Why:** LangSmith calculates costs from these exact token counts; estimating them would give false cost data.

**Test:** `test_it_returns_the_real_token_counts` checks the token mapping, `test_it_reports_how_long_the_call_took` verifies duration is present.

### FR3: Retry on failure
If `generate_content()` raises any exception, retry up to 3 attempts total with exponential backoff:
- Wait 1 second before the 2nd attempt
- Wait 2 seconds before the 3rd attempt
- Use tenacity's `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`

**Why:** Gemini can be temporarily overloaded (503) or rate-limited (429); retrying gives the desk better reliability.

**Test:** `test_a_failure_is_retried` confirms one failure leads to a retry and eventual success.

### FR4: Raise GeminiAPIError after exhausting retries
If all 3 attempts fail, raise `GeminiAPIError` with a short message like "Failed to reach Gemini after 3 attempts".

**Why:** The desk needs to distinguish between "Gemini unavailable" (show friendly error) and other errors.

**Test:** `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising GeminiAPIError.

## Guardrails

### G1: API key security
The API key is read from environment variable `GEMINI_API_KEY` only. The key must never be:
- Printed to console or logs
- Written to any file
- Included in error messages

**How enforced:** Use `os.getenv("GEMINI_API_KEY")` with no logging of the value. At Finish stage, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to verify no keys are staged.

**Test:** Manual inspection of code and the key check at Finish.

### G2: Preserve tracing
The given `@traceable` decorator must remain exactly as written so LangSmith receives the token counts and cost.

**How enforced:** Code review against the original `gemini_client.py`.

**Test:** Visual inspection during code review and verification that `uv run ask.py` completes without errors.

### G3: Don't modify locked files
Given files are unchanged: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`, and all constants/imports in `gemini_client.py` except the body of `call_gemini()`.

**How enforced:** Only edit the function body of `call_gemini()`.

**Test:** Git diff shows changes only to `gemini_client.py` function body.

## Success Criteria
1. `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with token counts > 0
3. `uv run check.py` - every check passes

## Out of Scope
- Multi-turn conversation history (Module 1 handles single messages only)
- Image input support
- Streaming responses
- Customizing retry parameters beyond the specified 3 attempts
