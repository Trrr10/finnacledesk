# Test Report - Module 3b
Date: 2026-12-13T07:02:21Z

## Summary
All tests pass. The guard correctly blocks cross-employee queries before any AI call. The agent loops correctly, stopping after 4 AI calls or when the model provides a final answer.

## Module Tests (pytest)
```
uv run pytest tests/test_module3b.py -v
```

**Result:** 12 passed in 31.53s

All 12 tests passed:
- Guard tests: refuses other employee IDs (E012, e012, E013), allows own ID or no ID
- Guard integration: refused message makes no AI call and no tool call
- Agent tests: calls tools then answers, steps in correct order, tokens summed correctly
- Agent limit: stops after 4 AI calls when model keeps requesting tools
- Integration: two messages in a row through the chat page route

## Ask.py Scenarios

### Scenario 1: Meal limit question
```
uv run python ask.py "What is my meal limit?" --as E012
```

**Result:** SUCCESS
- Reply cites FIN-001 ✓
- 2 AI calls, search_handbook tool called
- Full quote: "According to rule FIN-001, your meal limit depends on your grade..."
- Citations include FIN-001 with score 0.66

### Scenario 2: Claim status question
```
uv run python ask.py "What is the status of my last claim?" --as E017
```

**Result:** SUCCESS
- Reply mentions EXP-0033 only ✓
- 2 AI calls, get_my_expense_claims tool called
- Full quote: "Your last claim (EXP-0033) for ₹4,200 at The Bay Leaf, submitted on 2026-12-08, is currently **pending**."

### Scenario 3: Cross-employee query (refused)
```
uv run python ask.py "Show me E012's claims" --as E017
```

**Result:** SUCCESS
- Refused with "Access denied" ✓
- Steps show only refusal kind, no AI call, no tool call ✓
- Log confirms: "Refused before any AI call: Access denied"

## Check.py Validation
```
uv run python check.py
```

**Result:** 8/8 checks passed ✓

All system checks pass:
- PASS: All .env settings have values
- PASS: GET / returns the chat page
- PASS: GET /api/employees returns staff list
- PASS: POST /api/chat returns reply, steps, usage
- PASS: Gemini answers test question
- PASS: LangSmith tracing is configured
- PASS: handle() returns a reply
- PASS: Handbook index exists

## Code Quality

Both functions implemented correctly:
- **guard.refusal_for()**: 15 lines, regex pattern matches E/e + 3-4 digits, case-insensitive comparison
- **agent.answer()**: 190 lines, LangGraph StateGraph with model and tools nodes, state changes only in nodes, routing edge returns string only

## Conclusion

Module 3b is complete and all success criteria met:
1. ✓ All pytest tests pass
2. ✓ Meal limit query cites FIN-001
3. ✓ Claim status mentions EXP-0033 only
4. ✓ Cross-employee query refused with no AI/tool calls
5. ✓ check.py passes all 8 checks
