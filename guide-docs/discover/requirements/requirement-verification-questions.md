# Requirement Verification Questions: Module 3a

## Question 1: Tool inputs and security
The tool needs to know which employee is asking. How should it determine this?

**A.** Accept an `employee_id` parameter that the AI model provides in the tool call.

**B.** Read the asker from `ctx.request_context.meta.asker_id`, which the system sets and the AI model never sees. The tool takes no inputs at all. **(Recommended)**

**C.** Accept an optional `employee_id` parameter, defaulting to the current user if not provided.

**D.** Other (please describe):

[Answer]: B

---

## Question 2: Data fields to return
Which fields from `data/expense_claims.csv` should each claim include?

**A.** Only the most important fields: claim_id, expense_date, amount, and status.

**B.** Every column in the CSV file: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, and submitted_on. **(Recommended)**

**C.** All fields except employee_id, since the caller already knows their own ID.

**D.** Other (please describe):

[Answer]: B

---

## Question 3: Date format
How should dates be formatted in the JSON response?

**A.** As ISO timestamps with time zones, for example "2026-12-07T00:00:00Z".

**B.** As YYYY-MM-DD strings, exactly as they appear in the CSV file, for example "2026-12-07". **(Recommended)**

**C.** As Unix timestamps (seconds since epoch).

**D.** Other (please describe):

[Answer]: B

---

## Question 4: Sort order
In what order should the claims be returned?

**A.** Oldest first by expense_date, so the employee sees their history chronologically.

**B.** Newest first by expense_date, so "my last claim" means the first item in the list. **(Recommended)**

**C.** Newest first by submitted_on, since that's when the desk received them.

**D.** Other (please describe):

[Answer]: B

---

## Question 5: Empty fields
Some pending claims have an empty `decided_by` field. How should this be handled?

**A.** Replace empty values with "PENDING" or "N/A" for clarity.

**B.** Return the field as an empty string or empty value, keeping the data exactly as it is in the file. **(Recommended)**

**C.** Omit the `decided_by` field entirely for pending claims.

**D.** Other (please describe):

[Answer]: B

---

## Question 6: Error message for missing asker
If a tool call comes in with no `asker_id` in the request metadata, what should the error say?

**A.** "Authentication required: unable to determine who is asking."

**B.** "No asker_id found in request metadata" or similar wording that includes the word "asker". **(Recommended)**

**C.** "Unauthorized: missing employee identification."

**D.** Other (please describe):

[Answer]: B

---

## Assumptions

Based on the existing code patterns and test requirements, I'm assuming:

1. **Data loading:** The tool will read `data/expense_claims.csv` on every call, not cache it in memory. This ensures the data is always current and keeps the implementation simple for this module.

2. **Unknown employees:** If the asker_id isn't found in the claims file (or the employee has no claims), the tool returns an empty list `[]` rather than an error. The test `test_an_unknown_employee_gets_no_claims` expects this.

3. **Input validation:** A Pydantic model with no fields will validate that the tool receives no inputs from the AI model, following the same pattern as `SearchHandbookInput` for the existing tool.

4. **Logging:** Any diagnostic messages will use the logger (which writes to stderr), never `print()`, to avoid breaking the MCP protocol over stdout.

5. **Amount format:** Amounts stay as integers (whole rupees) exactly as they appear in the CSV, with no currency symbol or decimal places.

