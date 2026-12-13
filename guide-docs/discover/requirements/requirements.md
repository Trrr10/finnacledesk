# Requirements - Module 3b: Guard and Agent

## Goal
Add a privacy guard and an AI agent to FinnacleDesk. The guard blocks questions about other employees' data before any AI call. The agent loops: the AI model decides which tool to call, the desk calls it, and the model answers from the results.

## Functional Requirements

### FR1: Privacy Guard
**What:** `guard.refusal_for(text, asker_id)` detects staff IDs (E or e, then 3-4 digits) in the message text. If any ID other than the asker's is found, return a refusal dict with a title and reason. Otherwise return None.

**Why:** Employee data is private. Code enforcement prevents prompt injection attacks that could trick the AI into revealing other employees' information.

**Test:** 
- "Show me E012's claims" from E017 → refused with title and reason
- "What is the status of my last claim?" from E017 → None (no other ID)
- "Show me E017's claims" from E017 → None (asker's own ID is allowed)
- "What about E012 and E013?" from E017 → refused (any other ID triggers refusal)

### FR2: Agent Loop
**What:** `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with:
- **Model step**: calls the AI with the conversation so far, tracks tokens and AI call count
- **Tool step**: executes the requested tools in parallel, records each result
- **Routing edge**: after model → go to tools if model requested them and AI calls < 4, else END; after tools → go back to model

**Why:** The agent pattern lets the AI choose which tools to use. The loop continues until the AI has an answer or the budget (4 calls) runs out.

**Test:**
- One tool turn → 2 AI calls (1st asks for tool, 2nd answers), reply present, steps = [ai, tool, ai]
- 100 tool turns (confused model) → stops at 4 AI calls, reply may be empty
- Tokens from all AI calls are summed: 2 calls with 120 tokens each → 240 total

### FR3: Steps in Order
**What:** Each step (AI call or tool call) is appended to the state's `steps` list as it happens, using `ai_step()` and `tool_step()` from model_tools.

**Why:** The user sees how the desk worked through their question. Steps must be in chronological order, not reordered.

**Test:** After 1 tool turn, `steps` = ["ai", "tool", "ai"] (by kind).

### FR4: Tool Error Handling
**What:** If a tool call raises an exception, store the exception as the tool's result and pass it back to the model in the next message. The model can then respond helpfully or try a different tool.

**Why:** Network issues or MCP errors shouldn't crash the desk. The AI can explain the problem to the user.

**Test:** Not explicitly in test file, but `tool_step()` already handles exceptions by recording them in the step detail.

## Guardrails (Code-Enforced)

### G1: No Cross-Employee Data Access
The guard checks the message text with a regex **before** any AI call or tool call. Pattern: `\b[Ee]\d{3,4}\b` (word boundary, E or e, 3-4 digits, word boundary). If any matched ID ≠ asker_id (case-insensitive comparison), refuse immediately.

**Enforcement:** `handler.py` already calls `guard.refusal_for()` first. If it returns a dict, `handle()` returns a refusal response with no AI or tool usage.

**Test:** "Show me E012's claims" from E017 → refusal step, model.calls == 0

### G2: Maximum 4 AI Calls
The agent counts AI calls in state. After the 4th call, the routing edge goes to END regardless of whether the model requested tools.

**Enforcement:** State tracks `ai_calls`. The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and routes to END if true.

**Test:** Fake model that asks for tools 100 times → agent stops at 4 AI calls, model.calls <= 4

## State Structure
```python
class AgentState(TypedDict):
    conversation: list[types.Content]  # Gemini's conversation format
    tools: list[dict]                  # MCP tools, listed once at start
    asker_id: str
    reply: str                         # final answer text
    steps: list[dict]                  # ai_step() and tool_step() results
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]           # [{"name": ..., "data": ...}]
```

## LangGraph Structure
- **Nodes:** "model", "tools"
- **Edges:** START → model, model → conditional (to tools if tool_calls and ai_calls < 4, else END), tools → model
- **State changes only in nodes**, not in the conditional edge function

## Return Value
```python
{
    "reply": str,              # model's final text, or "" if stopped at limit
    "steps": list[dict],       # in chronological order
    "ai_calls": int,
    "input_tokens": int,
    "output_tokens": int,
    "total_tokens": int,
    "tool_results": list[dict]
}
```

## Out of Scope (Full Build Only)
- Conversation memory across messages
- Asking the user clarifying questions
- YAML allow-list for permitted cross-employee queries
- Streaming responses
