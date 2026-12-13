# Execution Plan - Module 3b

## Files to Change

### 1. guard.py
**Current state:** Empty `refusal_for()` function with NotImplementedError

**Changes:**
- Import `re` for regex pattern matching
- Implement `refusal_for(text, asker_id)`:
  - Compile regex pattern `\b[Ee]\d{3,4}\b` to find staff IDs (E/e + 3-4 digits as whole words)
  - Find all staff IDs in the message text
  - Compare each found ID (case-insensitive) with asker_id
  - If any ID ≠ asker_id, return `{"title": "...", "reason": "..."}`
  - Otherwise return None

**Why first:** The guard runs before the agent in `handler.py`, and it's simpler to test independently.

### 2. agent.py
**Current state:** Empty `answer()` function with NotImplementedError

**Changes:**
- Import necessary types: `TypedDict`, LangGraph classes (`StateGraph`, `START`, `END`), `types.Content` from google.genai
- Import the helper functions from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Define `AgentState(TypedDict)` with fields: conversation, tools, asker_id, reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results
- Implement `model_step(state)`: 
  - Call the AI model with current conversation and tools
  - Increment ai_calls
  - Accumulate tokens
  - Append ai_step() to steps
  - Store the model's reply text and content
  - Return updated state
- Implement `tool_step(state)`:
  - For each tool call requested by the model, call it via MCP
  - Record each result in tool_results as `{"name": ..., "data": ...}`
  - Append tool_step() to steps for each call
  - Build tool_reply() message and append to conversation
  - Return updated state
- Implement `should_continue(state)` routing function:
  - If ai_calls >= MAX_AI_CALLS, return "end"
  - If last message has tool_calls, return "tools"
  - Otherwise return "end"
- Build the StateGraph:
  - Add nodes: "model" and "tools"
  - Add edges: START → "model", "tools" → "model", "model" → conditional edge using should_continue
  - Compile and invoke with initial state
- Return the required dict with reply, steps, ai_calls, tokens, and tool_results

**Why second:** The agent depends on understanding the full flow, and it's the more complex piece.

## Tests to Write

No new test files needed. The existing `tests/test_module3b.py` is locked and comprehensive:
- Guard tests: refuse other IDs, allow own ID or no ID
- Agent tests: tool calls, step ordering, token accumulation, 4-call limit
- Integration test: two messages through the chat route

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module3b.py` - all tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls
5. `uv run check.py` - all checks must pass

## What We Will Not Do

The module prompt explicitly excludes:
- Conversation memory across messages (each message starts fresh)
- Asking clarifying questions back to the user
- YAML allow-list for permitted cross-employee queries
- Any changes to the given files: `mcp_runtime.py`, `model_tools.py`, `handler.py`, `tests/test_module3b.py`

These features are in the full build shown by the facilitator, not in this module.

## Estimated Scope

Two functions, approximately:
- `guard.refusal_for()`: ~15 lines (regex, comparison logic)
- `agent.answer()`: ~100 lines (TypedDict, 2 step functions, routing function, graph construction)

Both are in the same module (guard and agent work together) but can be implemented and tested incrementally.
