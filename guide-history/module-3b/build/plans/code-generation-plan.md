# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module at the top of guard.py
- [x] Define regex pattern `STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3,4}\b')` as a module constant
- [x] In `refusal_for(text, asker_id)`:
  - [x] Find all staff IDs in text using `STAFF_ID_PATTERN.findall(text)`
  - [x] Convert asker_id to uppercase for comparison
  - [x] Check each found ID (converted to uppercase) against asker_id
  - [x] If any ID != asker_id, return dict with title and reason
  - [x] Otherwise return None
- [x] Test: Run `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id`
- [x] Test: Run `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own`

## Step 2: Import dependencies in agent.py
- [x] Import `time` for timing tool calls
- [x] Import `TypedDict` from typing
- [x] Import LangGraph: `from langgraph.graph import StateGraph, START, END`
- [x] Import Gemini types: `from google.genai import types`
- [x] Import MCP types: `from mcp import ClientSession`
- [x] Import model_tools helpers: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`

## Step 3: Define AgentState TypedDict
- [x] Create `class AgentState(TypedDict)` with fields:
  - [x] `conversation: list[types.Content]` - Gemini conversation history
  - [x] `tools: list[dict]` - MCP tools from list_tools()
  - [x] `asker_id: str` - who is asking
  - [x] `reply: str` - final answer text from model
  - [x] `steps: list[dict]` - chronological list of ai_step() and tool_step() results
  - [x] `ai_calls: int` - count of AI calls made
  - [x] `input_tokens: int` - cumulative input tokens
  - [x] `output_tokens: int` - cumulative output tokens
  - [x] `total_tokens: int` - cumulative total tokens
  - [x] `tool_results: list[dict]` - results in format [{"name": str, "data": any}]

## Step 4: Implement model_step(state)
- [x] Define `async def model_step(state: AgentState) -> AgentState:`
- [x] Call `result = await call_model(state["conversation"], state["tools"])`
- [x] Increment `state["ai_calls"] += 1`
- [x] Accumulate tokens from result["usage_metadata"]
- [x] Append `ai_step(state["ai_calls"], result)` to state["steps"]
- [x] Store `state["reply"] = result["text"]` (may be empty if only tool calls)
- [x] Append `result["content"]` to state["conversation"]
- [x] Return state

## Step 5: Implement tool_step(state)
- [x] Define `async def tool_step(state: AgentState) -> AgentState:`
- [x] Get tool_calls from last message in conversation (model's most recent response)
- [x] For each tool call:
  - [x] Record start time
  - [x] Try calling `result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
  - [x] Catch exceptions and store as result
  - [x] Calculate elapsed seconds
  - [x] Append `tool_step(call.name, result, seconds)` to state["steps"]
  - [x] Append `{"name": call.name, "data": result}` to state["tool_results"]
  - [x] Build list of (call, result) tuples
- [x] Create tool reply message: `tool_reply(calls_and_results)`
- [x] Append tool reply to state["conversation"]
- [x] Return state

## Step 6: Implement should_continue routing function
- [x] Define `def should_continue(state: AgentState) -> str:`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return "end"
- [x] Get last message from conversation (most recent model response)
- [x] If message has tool_calls (check parts for function_call), return "tools"
- [x] Otherwise return "end"

## Step 7: Build and compile StateGraph
- [x] In `answer()`, create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)`
- [x] Add nodes: `graph.add_node("tools", tool_step)`
- [x] Add edge: `graph.add_edge(START, "model")`
- [x] Add conditional edge: `graph.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})`
- [x] Add edge: `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`

## Step 8: Initialize state and invoke graph
- [x] Await `tools = await list_tools(session)`
- [x] Create initial state dict with:
  - [x] conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - [x] tools: from list_tools()
  - [x] asker_id: parameter
  - [x] reply: ""
  - [x] steps: []
  - [x] ai_calls: 0
  - [x] input_tokens, output_tokens, total_tokens: 0
  - [x] tool_results: []
  - [x] session: the ClientSession parameter (for tool_step to use)
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with reply, steps, ai_calls, tokens, and tool_results from final_state

## Step 9: Test guard integration
- [x] Run `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call`
- [x] Verify refusal step appears and model.calls == 0

## Step 10: Test agent behavior
- [x] Run `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls`
- [x] Run `uv run pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page`

## Step 11: Run all module tests
- [x] Run `uv run pytest tests/test_module3b.py` and verify all pass

## Step 12: Run ask.py scenarios
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 cited
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify EXP-0033 mentioned
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refused with no AI/tool calls

## Step 13: Run check.py
- [x] Run `uv run check.py` and verify all checks pass
