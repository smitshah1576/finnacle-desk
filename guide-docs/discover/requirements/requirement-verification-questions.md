# Requirement Verification Questions - Module 3a

## Question 1: Date sorting for same-day claims
If two claims have the same `expense_date`, how should they be ordered?

A. By `submitted_on` date (newest submission first)  
B. By `claim_id` alphabetically  
C. By amount (highest first)  
D. Other (please describe)

**Recommended:** A — `submitted_on` is the natural tiebreaker when expense dates match, and it matches banking practice.

[Answer]:
A

---

## Question 2: Error response format
When the tool fails (for example, no asker in _meta), should the error be:

A. Raised as a Python exception (the test expects `result.isError` to be True)  
B. Returned as JSON with an error field  
C. Logged only, with an empty list returned  
D. Other (please describe)

**Recommended:** A — The test checks `result.isError`, so we raise an exception and let FastMCP/MCP wrap it.

[Answer]:
A
---

## Question 3: Field inclusion for decided_by
The `decided_by` field in the CSV is empty for pending claims. Should the tool:

A. Include `decided_by` in the JSON, as an empty string or null for pending claims  
B. Omit `decided_by` from the JSON entirely  
C. Include it only when it has a value  
D. Other (please describe)

**Recommended:** A — The test checks for 8 specific fields including this one, so include it in every claim. Use empty string to match the CSV.

[Answer]:
A
---

## Question 4: Amount data type
Should the `amount` field in the JSON response be:

A. A number (integer or float): `"amount": 4200`  
B. A string: `"amount": "4200"`  
C. A string with currency: `"amount": "₹4200"`  
D. Other (please describe)

**Recommended:** A — Amounts are numeric in the CSV, and the description says "amounts in rupees" (the unit), so return a number. The AI model can format it.

[Answer]:
A
---

## Question 5: Reading the CSV
Should the tool:

A. Read `data/expense_claims.csv` on every call  
B. Load the CSV once when the server starts and cache it  
C. Use a database or ChromaDB instead  
D. Other (please describe)

**Recommended:** A — This is a learning project with 6 claims. Reading on every call is simple, testable, and matches the handbook tool's pattern of doing work per call.

[Answer]:
A
---

## Question 6: Logging level
When the tool is called, should it log:

A. At INFO level with the asker's ID (like `search_handbook` does)  
B. At DEBUG level only  
C. No logging at all  
D. Other (please describe)

**Recommended:** A — Match the existing pattern: `logger.info("get_my_expense_claims called by %s", asker_id)`. Consistent logging helps with debugging and auditing.

[Answer]:
A
---

## Assumptions

1. **CSV structure is stable:** The CSV has the 9 columns the test expects, in any order, with headers.
2. **No corrupt data:** Every row has values for `claim_id`, `employee_id`, `expense_date`, and `submitted_on`. We won't add defensive checks for missing dates.
3. **Date format in CSV is YYYY-MM-DD:** The test checks `expense_date == "2026-12-07"`, so we return dates as-is from the CSV.
4. **Path to CSV:** The server runs from the project root (the `StdioServerParameters` sets `cwd`), so `data/expense_claims.csv` is the correct relative path.
5. **Empty result for unknown employee:** If the asker_id is not in the CSV at all (like E999), return an empty list, not an error. The test expects this.
