# Code Generation Plan - Module 3a

## Steps

### Step 1: Add the empty input model
- [x] Add `GetMyExpenseClaimsInput` class after `SearchHandbookInput`
- [x] It inherits from `BaseModel`
- [x] It has no fields (empty class body with just `pass`)
- [x] This ensures the tool's input schema has no properties

**Why:** The Pydantic model validates tool arguments. An empty model means the AI model cannot pass any arguments, so it cannot specify which employee's claims to fetch.

---

### Step 2: Add the tool function skeleton
- [x] Add `@mcp.tool()` decorator
- [x] Define `get_my_expense_claims()` function
- [x] Add `ctx: Context` parameter to access request metadata
- [x] Add the docstring describing the tool for the AI model

**Why:** The decorator registers the function as an MCP tool. The docstring is what the AI model sees when deciding whether to call this tool.

---

### Step 3: Read and validate the asker
- [x] Use `getattr(ctx.request_context.meta, "asker_id", None)` to read who is asking
- [x] Check if `asker_id` is None
- [x] If None, raise `ValueError("No asker ID in request metadata")`
- [x] Log the call at INFO level: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** Security first. The asker must come from the system (the desk's backend), not from the AI model. If it's missing, fail closed with a clear error.

---

### Step 4: Read the CSV file
- [x] Import `csv` module at the top of the file
- [x] Open `data/expense_claims.csv` with `open()` and `csv.DictReader`
- [x] Read all rows into a list of dictionaries

**Why:** We need to read the claims data. `DictReader` gives us each row as a dictionary with column names as keys, matching the JSON format we'll return.

---

### Step 5: Filter claims for the asker
- [x] Loop through the rows
- [x] Keep only rows where `row["employee_id"] == asker_id`
- [x] Store the filtered claims in a list

**Why:** An employee must only see their own claims. This is the core security requirement.

---

### Step 6: Convert amount to integer
- [x] For each claim in the filtered list, convert `claim["amount"]` from string to int
- [x] Use `int(claim["amount"])`

**Why:** The CSV stores amounts as strings, but the requirements say to return them as numbers. The test checks this.

---

### Step 7: Sort claims newest first
- [x] Sort the claims list by `expense_date` descending, then `submitted_on` descending
- [x] Use `sorted(claims, key=lambda c: (c["expense_date"], c["submitted_on"]), reverse=True)`

**Why:** The requirements say "newest first". The test for E012 expects EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20).

---

### Step 8: Return as JSON
- [x] Import `json` at the top (already imported)
- [x] Return `json.dumps(claims, ensure_ascii=False)`

**Why:** MCP tools return strings. The desk expects JSON, so we serialize the list of claim dictionaries.

---

### Step 9: Verify the import statements
- [x] Check that `csv` is imported
- [x] Check that `json` is already imported
- [x] Check that `Context` and `BaseModel` are imported (already there)

**Why:** Python needs imports before we use them. `json` and the FastMCP types are already in the file; we're adding `csv`.
