# Requirement Verification Questions - Module 3b

## Question 1: Staff ID format matching
Should the guard match staff IDs with strict format (letter E followed by exactly 3 digits), or should it also match variations like "E12" (2 digits) or "E0012" (4 digits)?

**Options:**
A. Match only E followed by exactly 3 digits (E012, e017, etc.)
B. Match E followed by any number of digits
C. Match E followed by 2-4 digits
D. Other (please describe)

**Recommended:** D - - Match the letter E or e, followed by 3 or 4 digits, as a whole word. Examples: E012, e017, E1234. Do not match E12 or E00123.

[Answer]: D

---

## Question 2: Multiple staff IDs in one message
If someone asks "What about E012 and E013?", should the guard refuse because it mentions other IDs, or only refuse if ALL mentioned IDs are not the asker's?

**Options:**
A. Refuse if any mentioned ID is not the asker's
B. Refuse only if all mentioned IDs are not the asker's
C. Allow multiple IDs if the asker's ID is among them
D. Other (please describe)

**Recommended:** A - The guardrail is to prevent asking about other employees' data. If a message mentions any other employee's ID, it should be refused.

[Answer]: A

---

## Question 3: State management in LangGraph
The agent needs to track AI calls, tokens, steps, tool results, and the conversation. Should we use a TypedDict for the state, or a Pydantic model?

**Options:**
A. TypedDict (lighter, matches the return dict structure)
B. Pydantic model (more validation)
C. Plain dict (simplest)
D. Other (please describe)

**Recommended:** A - TypedDict provides type hints without extra validation overhead, and matches the dict structure we return.

[Answer]: A

---

## Question 4: Tool error handling
When a tool call fails (MCP tool returns an error), should the agent:

**Options:**
A. Pass the error back to the model and let it decide what to do
B. Stop immediately and return an error response
C. Retry the tool call once before passing the error to the model
D. Other (please describe)

**Recommended:** A - The model can read the error and either try a different tool or give a helpful answer. The tests show tool results being returned even on failure.

[Answer]: A

---

## Question 5: Stopping condition priority
When the agent reaches MAX_AI_CALLS (4 calls), and the model's 4th response includes both text AND a tool request, should we:

**Options:**
A. Return the text from the 4th call and ignore the tool request
B. Stop with an empty reply because we can't complete the tool request
C. Make the tool call anyway (allowing 5 AI calls total in edge case)
D. Other (please describe)

**Recommended:** A - The test says "stops after at most 4 AI calls", and we should return whatever answer we have rather than leaving it blank.

[Answer]: A

---

## Assumptions

1. **Staff ID case-insensitivity**: The guard checks both uppercase and lowercase (E012 and e012) as shown in the test cases.

2. **Conversation structure**: Each message starts fresh with the user's question - no conversation history is passed to the agent (the full build has this, but not Module 3b).

3. **Tool results format**: Tool results are stored as `{"name": tool_name, "data": result}` to match what `handler.py` expects for citations.

4. **Step ordering**: Steps are appended as they happen (AI call, then tool calls, then next AI call), not reordered afterward.

5. **LangGraph version**: We use LangGraph 1.2.16 as pinned in pyproject.toml, which supports StateGraph, START, END constants.

6. **Empty reply handling**: If the model never provides text (only tool calls until the limit), we return an empty string as the reply, as indicated by the test.
