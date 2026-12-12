# Requirement Verification Questions for Module 1

## Question 1: Retry behavior for different error types
When `generate_content()` raises an exception, should the retry mechanism retry for all exception types, or only for specific ones (like network errors, 503 Service Unavailable, rate limiting)?

**Options:**
- A. Retry for all exceptions
- B. Retry only for specific exceptions (network errors, 503, 429 rate limit)
- C. Retry only for RuntimeError (as the test shows)
- D. Other (please describe)

**Recommended:** A
**Reason:** The tests show RuntimeError being retried, and in production we want to be resilient to any transient failure. If Gemini is truly unavailable or the input is invalid, three attempts will all fail quickly and we'll raise GeminiAPIError.

[Answer]: A - Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them.

---

## Question 2: What should duration measure?
The return value includes a `duration` field. Should this measure only the successful call's time, or the total time including all retry attempts and their wait periods?

**Options:**
- A. Only the successful call's duration
- B. Total time including retries and wait periods
- C. Sum of all attempt durations, excluding wait time
- D. Other (please describe)

**Recommended:** B
**Reason:** From an operator's perspective, "how long did this request take?" includes waiting for retries. This matches what the user experiences.

[Answer]: B - Yes: the total time, including the retries and waits, as the docstring says.

---

## Question 3: Empty response handling
If Gemini returns a successful response but `response.text` is empty or None, what should `call_gemini()` return?

**Options:**
- A. Return empty string "" for reply
- B. Raise GeminiAPIError 
- C. Retry (count as a failed attempt)
- D. Other (please describe)

**Recommended:** A
**Reason:** The docstring says 'reply: the answer's text ("" if there is none)', so an empty response is valid and should be returned as "".

[Answer]: A - Return the empty string as it is.

---

## Question 4: GeminiAPIError message
When all 3 retry attempts fail, what message should the GeminiAPIError contain?

**Options:**
- A. Generic message like "Gemini API unavailable after 3 attempts"
- B. Include the last exception's message
- C. Count and type of errors seen
- D. Other (please describe)

**Recommended:** A
**Reason:** The instructions say "raise GeminiAPIError with a short message." A generic message is clearer than exposing internal error details to the application layer. handler.py converts this to a friendly user message anyway.

[Answer]: A - A short message such as 'Failed to reach Gemini after 3 attempts'; handler.py turns it into the friendly reply. Nothing logs the key or the settings.

---

## Question 5: Token count field names
The response's `usage_metadata` has fields `prompt_token_count`, `candidates_token_count`, `total_token_count`. Should the returned dict use these same names, or rename them to `input_tokens`, `output_tokens`, `total_tokens`?

**Options:**
- A. Use Gemini's names: prompt_token_count, candidates_token_count, total_token_count
- B. Rename to: input_tokens, output_tokens, total_tokens
- C. Include both sets of names
- D. Other (please describe)

**Recommended:** B
**Reason:** The test expects `usage["input_tokens"]`, and handler.py reads `tokens["input_tokens"]`. The function's docstring explicitly says to return `{"input_tokens", "output_tokens", "total_tokens"}`.

[Answer]: B - Map them: prompt_token_count to input_tokens, candidates_token_count to output_tokens, total_token_count to total_tokens, read from usage_metadata.

---

## Question 6: Timing measurement placement
Should the `time.time()` calls for duration measurement wrap the retry decorator (measuring total time) or be inside the retry loop (measuring only the last attempt)?

**Options:**
- A. Outside the retry decorator (total time)
- B. Inside, applied by the decorator to each attempt
- C. Manual timing inside the function body
- D. Other (please describe)

**Recommended:** C
**Reason:** We need to measure total duration including retries, and tenacity's decorator wraps the function. The clearest approach is to record `start_time = time.time()` at the start of `call_gemini()`, then calculate `duration = time.time() - start_time` before returning.

[Answer]: C

---

## Assumptions

Based on the given code and tests, I'm assuming:

1. **The `@traceable` decorator stays exactly as written** and I don't modify it
2. **The retry mechanism wraps the actual API call**, not the entire function (so duration timing is outside the decorated helper)
3. **All library versions in pyproject.toml are correct** as instructed
4. **The MODEL_NAME constant is correct** ("gemini-3.5-flash-lite")
5. **handler.py correctly processes the return dict** with the keys "reply", "usage_metadata", and "duration"
6. **LangSmith reads token counts from the "usage_metadata" dict** in the return value to calculate cost

Please review these questions and provide your answers. If any assumptions are incorrect, please let me know.
