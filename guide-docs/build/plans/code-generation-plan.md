# Code Generation Plan - Module 4: decide_claim()

## File: claim_rules.py

### Step 1: Write helper function `_normalize_vendor(vendor: str) -> str`
- [X] Convert to uppercase with `.upper()`
- [X] Split into words and rejoin with single spaces to remove extra spaces
- [X] Strip leading/trailing whitespace
- [X] Example: "Cafe  Aroma " → "CAFE AROMA"

### Step 2: Write helper function `_format_rupees(amount: float) -> str`
- [X] Check if amount is a whole number
- [X] Format with comma separators: `f"₹{amount:,.0f}"` for whole, `f"₹{amount:,.2f}"` for decimals
- [X] Example: 2500.0 → "₹2,500", 1234.56 → "₹1,234.56"

### Step 3: Parse expense_date to date object
- [X] Import datetime at top if not already imported
- [X] Parse claim["expense_date"] string as date: `date.fromisoformat(claim["expense_date"])`
- [X] Store in variable `expense_date` for use in age calculation and duplicate check

### Step 4: Build duplicate detection set from earlier_claims
- [X] Create empty set: `earlier_set = set()`
- [X] Loop through each claim in earlier_claims
- [X] For each: normalize the vendor, keep expense_date as string
- [X] Add tuple `(normalized_vendor, expense_date)` to set
- [X] This runs once before any checks

### Step 5: Implement FIN-001 meal limit check
- [X] Get grade from claim: `grade = claim.get("grade", "").strip()`
- [X] Get meal_limit dict from rules: `meal_limit = rules.get("meal_limit", {})`
- [X] Look up limit: `limit = meal_limit.get(grade)`
- [X] If limit is None (grade not found or empty): check fails
  - [X] passed = False
  - [X] checked = "No meal limit found for grade '{grade}'" or "unknown grade"
- [X] Else: compare amount to limit
  - [X] passed = (claim["amount"] <= limit)
  - [X] checked = "{formatted_amount} against the grade {grade} limit of {formatted_limit}"
- [X] Create check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": ..., "passed": ...}`
- [X] Store in variable `check_fin001`

### Step 6: Implement FIN-003 deadline check
- [X] Get max_age_days from rules: `max_age_days = rules.get("max_age_days", 30)`
- [X] Calculate age in days: `age_days = (today - expense_date).days`
- [X] Check if within limit: `passed = (age_days <= max_age_days)`
- [X] Create checked description: "{age_days} days old (deadline: {max_age_days} days)"
- [X] Create check dict: `{"rule_id": "FIN-003", "name": "Filed within deadline", "checked": ..., "passed": ...}`
- [X] Store in variable `check_fin003`

### Step 7: Implement FIN-008 duplicate check
- [X] Normalize the claim's vendor: `normalized = _normalize_vendor(claim["vendor"])`
- [X] Create lookup key: `(normalized, claim["expense_date"])`
- [X] Check if in set: `is_duplicate = (normalized, claim["expense_date"]) in earlier_set`
- [X] passed = not is_duplicate
- [X] If duplicate: checked = "Duplicate: {normalized} on {expense_date}"
- [X] If not duplicate: checked = "No duplicate found (unique vendor and date)"
- [X] Create check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate claim", "checked": ..., "passed": ...}`
- [X] Store in variable `check_fin008`

### Step 8: Determine final decision and decided_by
- [X] Create checks list: `checks = [check_fin001, check_fin003, check_fin008]`
- [X] Check FIN-008 first (duplicate): if not check_fin008["passed"]:
  - [X] decision = "refused", decided_by = "FIN-008"
- [X] Else check FIN-003 (deadline): elif not check_fin003["passed"]:
  - [X] decision = "refused", decided_by = "FIN-003"
- [X] Else check if all three passed: elif all(c["passed"] for c in checks):
  - [X] decision = "approved", decided_by = "AUTO-001"
- [X] Else (FIN-001 failed or unknown grade):
  - [X] decision = "manager_review", decided_by = ""

### Step 9: Return the result dictionary
- [X] Return: `{"decision": decision, "decided_by": decided_by, "checks": checks}`

### Step 10: Remove the NotImplementedError line
- [X] Delete: `raise NotImplementedError("Module 4: fill in decide_claim()")`

## Verification After Implementation

After writing the code, run these commands in order and verify output:

1. [ ] `uv run pytest tests/test_module4.py -v` - all 11 tests pass
2. [ ] `uv run pytest` - all tests including earlier modules pass  
3. [ ] `uv run ask.py --receipt receipts/RC-14.png --as E012` - reads receipt
4. [ ] `uv run ask.py "Yes, file it" --as E012` - shows "Approved automatically (AUTO-001)"
5. [ ] `uv run check.py` - all checks pass

## Key Implementation Notes

- **Date parsing**: Use `date.fromisoformat()` for ISO format strings like "2026-12-07"
- **Set construction**: Build once before checks, not inside the duplicate check
- **Vendor normalization**: Apply to both earlier_claims and current claim
- **Check order**: Always FIN-001, FIN-003, FIN-008 in the checks list
- **Decision priority**: FIN-008 (duplicate) > FIN-003 (deadline) > FIN-001 (limit) > approved
- **Fail-safe**: Any uncertainty (no limit, unknown grade) → manager_review, never approved
