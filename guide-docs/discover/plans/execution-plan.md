# Execution Plan - Module 4

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide expense claims using three rules in pure Python code.

## Files to Change

### 1. `claim_rules.py` (ONLY file to change)
Replace the `raise NotImplementedError` with the implementation:
- Helper function to normalize vendor names (uppercase, strip extra spaces)
- Helper function to format rupee amounts for check descriptions
- Build set of (normalized_vendor, date) pairs from earlier_claims
- Check FIN-001: meal limit for the grade
- Check FIN-003: age in days from expense_date to today
- Check FIN-008: duplicate lookup in the set
- Determine final decision based on check results
- Return dict with decision, decided_by, checks

## Files NOT to Change
- `claim_decision.py` - given, already works
- `receipt_reader.py` - given
- `receipt_flow.py` - given
- `claims_store.py` - given
- `handler.py` - given
- `tests/test_module4.py` - locked tests

## Implementation Order

### Step 1: Helper functions
- `_normalize_vendor(vendor: str) -> str`: uppercase and strip extra spaces
- `_format_rupees(amount: float) -> str`: format as "₹2,500" with commas

### Step 2: Build duplicate detection set
- Extract (vendor, expense_date) from each claim in earlier_claims
- Normalize vendor name before adding to set
- Parse expense_date string to keep as string in set (we'll compare dates separately)

### Step 3: Implement FIN-001 meal limit check
- Look up grade in rules["meal_limit"]
- If grade not found or empty: check fails, description says "unknown grade"
- If found: compare amount <= limit
- Build check dict with rule_id="FIN-001", name, checked description, passed

### Step 4: Implement FIN-003 deadline check
- Parse expense_date string to date object
- Calculate age: (today - expense_date).days
- Compare age <= rules["max_age_days"]
- Build check dict with rule_id="FIN-003", name, checked description, passed

### Step 5: Implement FIN-008 duplicate check
- Normalize the claim's vendor
- Look up (normalized_vendor, expense_date) in the set
- Build check dict with rule_id="FIN-008", name, checked description, passed

### Step 6: Determine final decision
- Check if FIN-008 failed (duplicate): decision="refused", decided_by="FIN-008"
- Else check if FIN-003 failed (late): decision="refused", decided_by="FIN-003"
- Else check if FIN-001 failed or any check failed: decision="manager_review", decided_by=""
- Else all passed: decision="approved", decided_by="AUTO-001"

### Step 7: Return result
- Return dict with decision, decided_by, checks (list of three check dicts)

## Tests to Run

1. `uv run pytest tests/test_module4.py` - all 11 tests must pass
2. `uv run pytest` - all earlier module tests must still pass
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - should approve with AUTO-001
4. `uv run check.py` - all checks must pass

## What This Module Will NOT Do

This module only implements the core decision logic in `decide_claim()`. It does NOT:
- Add conversation memory (that's in the full build)
- Change the receipt reading flow
- Modify the claims database
- Add new MCP tools
- Change the UI
- Add status word translation (that's in the full build)

These are intentionally left out to keep the module focused on the pure decision function.

## Key Design Decisions

1. **Pure function**: Everything arrives as arguments, no external dependencies
2. **Set-based duplicates**: O(1) lookup performance regardless of claim count
3. **Fail-safe**: Unknown grades and over-limit claims go to manager_review, never approval
4. **All checks recorded**: Always run and record all three checks for auditability
5. **Duplicate precedence**: FIN-008 wins over FIN-003 when both fail
6. **Date arithmetic**: Compare as date objects, not strings
7. **Readable descriptions**: Format amounts and ages for human readers

