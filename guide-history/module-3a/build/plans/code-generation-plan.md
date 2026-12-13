# Code Generation Plan: Module 3a - Expense Claims Tool

## Steps

### Step 1: Create the Pydantic input validation model
- [x] Add `GetMyExpenseClaimsInput` class after `SearchHandbookInput`
- [x] Make it inherit from `BaseModel` with no fields
- [x] Add docstring explaining it enforces zero inputs

**Why:** This validates that the tool receives no arguments from the AI model, enforcing the security requirement that only the system can specify whose claims to retrieve.

---

### Step 2: Write the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Name the function `get_my_expense_claims`
- [x] Add `ctx: Context` as the only parameter (no other inputs)
- [x] Add return type annotation `-> str` (returns JSON string)

**Why:** The decorator registers the tool with MCP. The Context parameter gives us access to the request metadata where asker_id lives.

---

### Step 3: Write the tool's docstring for the AI model
- [x] Describe what the tool does: get claims for the asking employee
- [x] State it takes no input parameters
- [x] List what it returns: JSON list of claims, newest first
- [x] Describe each field with its format: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (integer rupees), status, decided_by (may be empty), submitted_on (YYYY-MM-DD)

**Why:** This docstring is what the AI model sees. It needs to know when to use the tool and how to interpret its results.

---

### Step 4: Read and validate the asker_id
- [x] Use `asker_id_from(ctx)` helper (already defined in the file) to get asker_id from metadata
- [x] Check if asker_id is None
- [x] If None, raise `ValueError` with message "No asker_id found in request metadata"
- [x] Add log statement: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** We must fail fast if we don't know who is asking. The error message must include "asker" to pass the test. Logging helps with debugging.

---

### Step 5: Read the expense claims CSV file
- [x] Import `csv` module at the top of the file
- [x] Import `Path` from `pathlib` at the top
- [x] Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to get the file path
- [x] Open the file and use `csv.DictReader` to read it
- [x] Convert the reader to a list of dictionaries

**Why:** DictReader gives us each row as a dictionary with column names as keys, which is exactly what we need to return as JSON.

---

### Step 6: Filter claims for the asker
- [x] Filter the claims list to include only rows where `row["employee_id"] == asker_id`
- [x] Store in a variable like `employee_claims`

**Why:** This is the core security requirement - an employee sees only their own claims.

---

### Step 7: Sort claims by expense_date descending
- [x] Sort `employee_claims` by `row["expense_date"]` in reverse order
- [x] Use `sorted(employee_claims, key=lambda x: x["expense_date"], reverse=True)`

**Why:** Newest first means the most recent expense_date appears first. The test verifies EXP-0031 (2026-12-02) comes before EXP-0027 (2026-11-20) for E012.

---

### Step 8: Return as JSON
- [x] Use `json.dumps(employee_claims, ensure_ascii=False)` to convert to JSON string
- [x] Return the JSON string

**Why:** MCP tools return strings. The `ensure_ascii=False` preserves any Unicode characters in vendor names.

---

### Step 9: Verify imports are correct
- [x] Check that `csv` is imported
- [x] Check that `Path` from `pathlib` is imported  
- [x] Check that `json` is already imported (it is, for search_handbook)
- [x] Check that no `print()` statements were added

**Why:** Missing imports cause runtime errors. Using print() breaks the MCP protocol. All logging must go through the logger.

---

## Implementation Notes

**Pattern to follow:** The existing `search_handbook` tool shows the pattern:
- Input validation with Pydantic
- Reading asker with `asker_id_from(ctx)` helper
- Logging the call
- Returning JSON with `json.dumps(..., ensure_ascii=False)`

**Security reminder:** The tool has zero parameters beyond `ctx`. The AI model never gets to specify an employee ID - it comes exclusively from the system through request metadata.

**Data reminder:** Return all fields exactly as they appear in the CSV. No transformations, no filtering of empty values, no adding currency symbols.

