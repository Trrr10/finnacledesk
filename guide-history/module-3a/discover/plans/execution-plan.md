# Execution Plan: Module 3a - Expense Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What changes:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**What to add:**
- A Pydantic input validation model with no fields (following the pattern of `SearchHandbookInput`)
- The tool function decorated with `@mcp.tool()`
- Logic to read `asker_id` from `ctx.request_context.meta` using `getattr()`
- Error handling when asker_id is None
- CSV file reading from `data/expense_claims.csv`
- Filtering claims by employee_id matching the asker
- Sorting by expense_date descending (newest first)
- Returning the filtered and sorted claims as JSON

**Why only this file:** The MCP server infrastructure (`mcp_runtime.py`) already passes the asker_id in the request metadata. The desk's handler (`handler.py`) already knows how to call MCP tools. We only need to add the tool itself.

## Tests to Write

No new test files needed. The module provides complete test coverage in `tests/test_module3a.py`, which includes:
- Tool existence check
- Security check (no inputs)
- Data isolation (employees see only their own claims)
- Sorting verification (newest first)
- Field completeness check
- Error handling (missing asker)
- Edge case (unknown employee)

These tests are locked and must not be modified.

## What We Will Not Do

**Will not modify `mcp_runtime.py`:** This file already correctly passes `asker_id` in the request metadata. No changes needed.

**Will not modify `handler.py`:** The agent that decides when to call tools is built in Module 3b. For now, the tool is tested directly through `tools_check.py` and the test suite.

**Will not modify `tests/test_module3a.py`:** These are regression tests that must pass as-is.

**Will not add caching:** The tool will read the CSV file on every call. The file is small (6 claims), and reading it fresh ensures the data is always current.

**Will not add input parameters:** Even optional parameters would create a security risk. The tool takes zero inputs.

**Will not transform data formats:** Dates stay as YYYY-MM-DD strings, amounts as integers, empty fields stay empty. The tool returns data exactly as it appears in the CSV, except filtered and sorted.

## Implementation Order

1. Create the empty Pydantic input model
2. Add the tool function with its docstring
3. Read the asker_id and validate it's present
4. Load and parse the CSV file
5. Filter claims by employee_id
6. Sort by expense_date descending
7. Return as JSON
8. Add logging for diagnostics
9. Run the tests and verify all pass

