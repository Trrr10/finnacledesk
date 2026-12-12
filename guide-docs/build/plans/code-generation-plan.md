# Code Generation Plan for Module 1

## Implementation Steps

### Step 1: Create the retry-decorated helper function
- [x] Define `_make_api_call(message_text: str, system_instruction: str)` inside `call_gemini()`
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why a helper:** Tenacity's `@retry` decorator needs a function to wrap. Keeping it separate from timing logic makes the code clearer.

### Step 2: Implement timing measurement
- [x] At the start of `call_gemini()`, record: `start_time = time.time()`
- [x] This captures the moment before any API attempts

**Why at the start:** We want total duration including all retries and wait periods, so timing wraps everything.

### Step 3: Call the helper with error handling
- [x] Wrap the call in try/except: `try: response = _make_api_call(message_text, system_instruction)`
- [x] Catch the last exception when retries are exhausted: `except Exception as e:`
- [x] Raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`

**Why this pattern:** Tenacity will retry automatically. When all attempts fail, it raises the last exception. We catch that and convert it to our custom error type.

### Step 4: Extract the response text
- [x] Get reply text: `reply = response.text if response.text else ""`
- [x] Handle None case with empty string as the docstring specifies

**Why check for None:** The API might return a response with no text in edge cases.

### Step 5: Extract and map token counts
- [x] Read Gemini's usage metadata: `usage = response.usage_metadata`
- [x] Map to standardized names:
  ```python
  usage_metadata = {
      "input_tokens": usage.prompt_token_count,
      "output_tokens": usage.candidates_token_count,
      "total_tokens": usage.total_token_count
  }
  ```

**Why map names:** handler.py and the tests expect these standardized field names. LangSmith reads this dict to calculate costs.

### Step 6: Calculate duration and return
- [x] Calculate elapsed time: `duration = time.time() - start_time`
- [x] Return dict with all three required fields:
  ```python
  return {
      "reply": reply,
      "usage_metadata": usage_metadata,
      "duration": duration
  }
  ```

**Why this structure:** Each field has a specific purpose - reply for the user, usage_metadata for cost tracking, duration for performance monitoring.

### Step 7: Run unit tests
- [x] Execute: `uv run pytest tests/test_module1.py`
- [x] Verify all tests pass (live test will be skipped)
- [x] Check the summary line shows the count of passed tests

### Step 8: Test with real Gemini API
- [x] Run: `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify it prints a reply
- [x] Verify usage shows real token counts > 0

### Step 9: Run full system check
- [x] Execute: `uv run check.py`
- [x] Verify every line shows PASS
- [x] This confirms the entire FinnacleDesk system works end-to-end

### Step 10: Test chat endpoint
- [x] Send test request to `POST /api/chat` via TestClient (check.py does this)
- [x] Confirm response includes reply, steps, and usage fields
- [x] This validates the web interface integration

## Code Structure

```python
@traceable(...)  # Given decorator - leave unchanged
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """Docstring - leave unchanged"""
    
    # Step 1: Helper with retry decorator
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def _make_api_call(msg: str, instruction: str):
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=msg,
            config=types.GenerateContentConfig(system_instruction=instruction)
        )
        return response
    
    # Step 2: Start timing
    start_time = time.time()
    
    # Step 3: Call with error handling
    try:
        response = _make_api_call(message_text, system_instruction)
    except Exception as e:
        raise GeminiAPIError("Failed to reach Gemini after 3 attempts")
    
    # Step 4: Extract text
    reply = response.text if response.text else ""
    
    # Step 5: Map token counts
    usage = response.usage_metadata
    usage_metadata = {
        "input_tokens": usage.prompt_token_count,
        "output_tokens": usage.candidates_token_count,
        "total_tokens": usage.total_token_count
    }
    
    # Step 6: Calculate duration and return
    duration = time.time() - start_time
    return {
        "reply": reply,
        "usage_metadata": usage_metadata,
        "duration": duration
    }
```

## Verification Checklist

After implementation, verify:
- [ ] All imports remain unchanged (genai, types, tenacity functions already imported)
- [ ] `@traceable` decorator line unchanged
- [ ] Function signature unchanged
- [ ] Docstring unchanged
- [ ] Only the function body is new code
- [ ] No logging or printing of API key
- [ ] No other files modified
