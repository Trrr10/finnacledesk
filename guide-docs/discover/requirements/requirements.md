# Requirements: Module 3a - Expense Claims Tool

## Goal
Add a new MCP tool `get_my_expense_claims` to the FinnacleDesk server that allows employees to retrieve their own expense claims. This tool must enforce strict data privacy: an employee can only see their own claims, never another employee's claims.

## Functional Requirements

### FR1: Tool Declaration
The tool is named `get_my_expense_claims` and is registered with the MCP server using the `@mcp.tool()` decorator in `finnacle_mcp_server/server.py`.

**How tested:** `test_the_tool_exists()` verifies the tool appears in the server's tool list.

### FR2: No Model-Controlled Inputs
The tool accepts no input parameters that the AI model can control. It reads who is asking from `ctx.request_context.meta.asker_id`, which the system sets through `mcp_runtime.py`.

**How tested:** `test_the_tool_takes_no_inputs()` checks that the tool's input schema has no properties. The Pydantic validation model ensures this at runtime.

### FR3: Return Employee's Claims Only
The tool returns a JSON list containing only the expense claims where `employee_id` matches the asker. Each claim includes all fields from the CSV: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, and submitted_on.

**How tested:** `test_an_employee_sees_only_their_own_claims()` verifies E017 sees only EXP-0033. `test_claims_come_newest_first()` verifies E012 sees only their two claims and no others.

### FR4: Newest First Ordering
Claims are sorted by `expense_date` in descending order (newest first), so "my last claim" is the first item in the list.

**How tested:** `test_claims_come_newest_first()` checks that E012's claims are ordered [EXP-0031, EXP-0027], where EXP-0031 has the later expense_date (2026-12-02 vs 2026-11-20).

### FR5: Data Format Preservation
Dates remain as YYYY-MM-DD strings, amounts as integers (rupees), and empty fields (like `decided_by` for pending claims) stay empty.

**How tested:** `test_each_claim_has_the_described_fields()` verifies all 8 fields are present and `expense_date` is formatted as "2026-12-07".

### FR6: Handle Unknown Employees
If the asker_id doesn't match any claims in the file, return an empty list `[]`.

**How tested:** `test_an_unknown_employee_gets_no_claims()` calls the tool as E999 and expects an empty list.

## Guardrails

### G1: Security - System Controls Identity
**What must never happen:** The AI model must never be able to specify which employee's claims to retrieve.

**How enforced:** The tool has zero input parameters. The employee ID comes exclusively from `getattr(ctx.request_context.meta, "asker_id", None)`, which the desk's infrastructure sets and the AI model never sees.

**How tested:** `test_the_tool_takes_no_inputs()` verifies the input schema is empty.

### G2: Security - No Call Without Identity
**What must never happen:** A call without a valid asker_id must not silently succeed or return all claims.

**How enforced:** If `asker_id` is None, the tool raises an error immediately with a message that includes the word "asker".

**How tested:** `test_a_call_with_no_asker_is_refused()` calls the tool without meta and verifies it returns an error containing "asker".

### G3: Protocol Safety - No stdout Contamination
**What must never happen:** Direct writes to stdout break the MCP protocol connection between the desk and the tool server.

**How enforced:** All logging uses `logger` (which writes to stderr), never `print()`.

**How tested:** Manual verification during development. If the protocol is broken, all tool calls fail with connection errors.

### G4: Consistency - Use Pinned Library Versions
**What must never happen:** Using a different version of the `mcp` library than the rest of the codebase could cause incompatibilities.

**How enforced:** The tool uses `mcp==1.30.0` as pinned in `pyproject.toml`. No version changes are made.

**How tested:** Manual inspection of `pyproject.toml` before and after implementation.

## Tool Description for the AI Model

The tool's docstring will tell the AI model:
- What it does: "Get the expense claims for the employee who is asking"
- What it returns: "A JSON list of claims, newest first by expense_date"
- Fields in each claim: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees as integer), status, decided_by (may be empty), submitted_on (YYYY-MM-DD)
- That it takes no input parameters

This description helps the model know when to use the tool and how to interpret its results.

