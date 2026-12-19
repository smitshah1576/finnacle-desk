# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This is the only file that changes in this module.

**What will be added:**
- An empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- The `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Accepts no arguments (the type annotation shows the empty model)
  - Takes `ctx: Context` to access request metadata
  - Reads `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Raises an error if `asker_id` is None
  - Reads `data/expense_claims.csv` using Python's `csv.DictReader`
  - Filters claims where `employee_id` matches the asker
  - Converts the `amount` field to an integer
  - Sorts by `expense_date` descending, then `submitted_on` descending
  - Returns the claims as a JSON string
  - Logs the call at INFO level
- The docstring describes what the tool returns, the 8 fields and their formats, and that it takes no input

## Files Created (None)
No new files. The CSV files and test file already exist.

## Tests to Run

### 1. `uv run pytest tests/test_module3a.py`
Runs all 7 tests in the locked test file. Must pass with 7 passed.

### 2. `uv run tools_check.py --as E017`
Calls the tool as employee E017. Must return only claim EXP-0033.

### 3. `uv run tools_check.py --as E012`
Calls the tool as employee E012. Must return claims EXP-0031 and EXP-0027 in that order.

### 4. `uv run check.py`
Runs all project validation checks. Must pass every line (8/8 checks).

## What We Will Not Do

- **No changes to given files:** `mcp_runtime.py`, `tests/test_module3a.py`, and the CSV files stay exactly as they are
- **No new data files:** We use the existing `data/expense_claims.csv`
- **No changes to pyproject.toml:** The `mcp` version stays at 1.30.0
- **No CSV caching or optimization:** Each tool call reads the file fresh
- **No extra validation:** We assume the CSV is well-formed
- **No handler.py changes yet:** Part 3b (later) will add the agent that decides when to call this tool

## Work Units

This is one unit of work:
1. Add the tool to `finnacle_mcp_server/server.py`
2. Run the 4 success criteria checks
3. Fix any failures
4. Confirm all checks pass
