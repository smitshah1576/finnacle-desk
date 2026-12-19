# Requirements - Module 3a: get_my_expense_claims Tool

## Goal
Add a secure MCP tool that returns an employee's own expense claims, sorted newest first, with no way for the AI model to request another employee's data.

## Functional Requirements

### FR1: Tool Registration
The MCP server exposes a tool named `get_my_expense_claims` that the desk's AI agent can discover and call.

**Test:** `test_the_tool_exists` checks the tool appears in `session.list_tools()`.

---

### FR2: No Input Parameters
The tool accepts zero arguments. Its Pydantic input model has no fields, so the AI model cannot specify an employee ID or any other filter.

**Test:** `test_the_tool_takes_no_inputs` checks the tool's `inputSchema` has no properties.

---

### FR3: Read Asker from Request Metadata
The tool reads the employee ID from `ctx.request_context.meta.asker_id` using `getattr()`, never from tool arguments. If `asker_id` is missing, the tool raises an exception with "asker" in the message.

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without _meta and expects `result.isError` to be True with "asker" in the error message.

---

### FR4: Return Only the Asker's Claims
The tool reads `data/expense_claims.csv`, filters rows where `employee_id` matches the asker, and returns them as a JSON list. An unknown employee ID gets an empty list.

**Test:** `test_an_employee_sees_only_their_own_claims` checks E017 sees only EXP-0033. `test_an_unknown_employee_gets_no_claims` checks E999 gets `[]`.

---

### FR5: Sort Newest First
Claims are sorted by `expense_date` descending (newest expense first), then by `submitted_on` descending as tiebreaker.

**Test:** `test_claims_come_newest_first` checks E012's claims come back as EXP-0031 (2026-12-02), then EXP-0027 (2026-11-20).

---

### FR6: Return Eight Fields per Claim
Each claim in the JSON list includes these fields exactly as they appear in the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (as a number), `status`, `decided_by` (empty string for pending claims), `submitted_on` (as YYYY-MM-DD string).

**Test:** `test_each_claim_has_the_described_fields` checks all 8 fields exist and that `expense_date` is a string in YYYY-MM-DD format.

---

### FR7: Clear Tool Description
The tool's docstring describes what it returns, the format of each field (dates as YYYY-MM-DD, amounts in rupees as numbers), and that it takes no input. This description is what the AI model sees.

**Test:** Manual review of the docstring and the tool's behavior when called through `tools_check.py`.

---

### FR8: Logging
The tool logs each call at INFO level with the asker's ID, matching the pattern of `search_handbook`.

**Test:** Manual check of stderr output when running `tools_check.py`.

---

## Guardrails

### G1: Security — Asker Identity Must Come from System, Never from Model
An employee must never see another employee's claims, no matter how the AI model writes the tool call. The tool enforces this by:

1. Accepting zero arguments, so the model cannot name an employee
2. Reading the asker from request metadata (`ctx.request_context.meta.asker_id`), which the desk's backend (`mcp_runtime.py`) sets based on the authenticated user, not on what the model says
3. Raising an error if `asker_id` is missing, so a misconfigured call fails closed

**Test:** The combination of `test_the_tool_takes_no_inputs` and `test_an_employee_sees_only_their_own_claims` proves the model cannot ask for someone else's data.

---

### G2: No Logging to Standard Output
The MCP server communicates over stdout using JSON-RPC. A single `print()` to stdout breaks the connection. All logging goes to stderr only, using Python's `logging` module.

**Test:** `tools_check.py` and the pytest suite run without connection errors.

---

## What We Will Not Do

- **No CSV caching:** The tool reads the CSV on every call. With 6 claims, performance is not a concern, and this keeps the tool simple and testable.
- **No data validation:** We assume the CSV is well-formed with all required fields present. This is a learning module, not production code.
- **No pagination:** The tool returns all of an employee's claims in one response. E012 has 2 claims; others have 0 or 1.
- **No filtering by status or date range:** The tool returns all claims. The AI agent can filter the results if needed.
