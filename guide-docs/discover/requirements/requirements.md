# Requirements: decide_claim() - Module 4

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim should be approved automatically, refused, or sent to a manager for review. The decision is made in pure Python code with no AI involvement, so no wording on a receipt can influence it.

## Functional Requirements

### FR1: FIN-001 Meal Limit Check
Check the claim amount against the meal limit for the employee's grade:
- Grade 1: ₹1,500 per meal
- Grade 2: ₹2,000 per meal  
- Grade 3: ₹2,500 per meal
- A claim exactly at the limit passes
- A claim one rupee over the limit goes to manager review

**Test:** Amount ₹2,500 for grade 3 passes; ₹2,501 goes to manager_review. Amount ₹1,800 for grade 1 goes to manager_review; for grade 2 it passes.

### FR2: FIN-003 Deadline Check
Check that the claim is filed within the max_age_days limit (30 days):
- Calculate age as: today (the course date) minus expense_date
- 30 days old passes
- 31 days old is refused with decided_by "FIN-003"

**Test:** Expense date 2026-11-09 with today 2026-12-09 (30 days) passes; 2026-11-08 (31 days) is refused.

### FR3: FIN-008 Duplicate Check
Refuse if an earlier claim from the same employee has the same vendor and expense date:
- Normalize vendor names to uppercase and remove extra spaces before comparing
- Build a set of (normalized_vendor, date) pairs from earlier_claims for O(1) lookup
- "Cafe  Aroma " matches "CAFE AROMA"

**Test:** Earlier claim with vendor "CAFE AROMA" on 2026-12-07; new claim with "Cafe  Aroma " on same date is refused with decided_by "FIN-008". Same vendor on different date is not a duplicate.

### FR4: All Three Rules Always Checked
Always check all three rules and record each result:
- Each check includes: rule_id, name, checked (plain English description), passed (boolean)
- Return all three checks in the checks list regardless of outcome

**Test:** Every result includes checks for FIN-001, FIN-003, and FIN-008.

### FR5: Decision Logic
Determine the final decision based on check results:
- **Refused**: If duplicate (FIN-008), refuse with decided_by "FIN-008"
- **Refused**: If past deadline (FIN-003) and not duplicate, refuse with decided_by "FIN-003"
- **Approved**: If all three rules pass, approve with decided_by "AUTO-001"
- **Manager Review**: Otherwise (over limit, unknown grade), send to manager_review with decided_by ""

**Test:** Duplicate claim that is also late is refused with "FIN-008" (duplicate wins). Unknown grade goes to manager_review.

### FR6: Unknown Grade Handling
If the employee's grade is empty or not in the meal_limit dictionary:
- FIN-001 check fails
- Decision is manager_review (never approval)
- This is fail-safe: we don't approve what we can't verify

**Test:** Grade "" goes to manager_review.

### FR7: Check Descriptions
Each check's "checked" field contains a readable description:
- FIN-001: "₹1,200 against the grade 3 limit of ₹2,500"
- FIN-003: "31 days old (deadline: 30 days)"
- FIN-008: "No duplicate found" or "Duplicate: CAFE AROMA on 2026-12-07"
- Use whole rupees with comma separators (₹2,500 not ₹2500.0)

**Test:** test_each_check_says_what_was_compared verifies check["checked"] is a non-empty string.

### FR8: Date Comparison
Compare dates as datetime.date objects, never as strings:
- Parse expense_date string to date object
- Subtract to get timedelta, then extract days
- This ensures correct calendar arithmetic

**Test:** Age calculation works correctly across month boundaries.

### FR9: Return Structure
Return a dictionary with:
- decision: "approved", "refused", or "manager_review"
- decided_by: "AUTO-001", "FIN-003", "FIN-008", or "" (empty for manager_review)
- checks: list of three check dicts, each with rule_id, name, checked, passed

**Test:** Every test verifies the return structure matches this shape.

### FR10: Pure Function
No side effects or external dependencies:
- No file I/O
- No database access
- No clock or datetime.now()
- No AI calls
- Everything needed arrives as arguments

**Test:** Tests call decide_claim() with only the four arguments and no setup.

## Guardrails

### G1: Fail-Safe Decision Making
Anything not clearly fine goes to manager_review, never to approval:
- Over the meal limit → manager_review
- Unknown grade (no limit entry) → manager_review
- Never approve when we can't verify the rules pass

**Enforcement:** Code checks grade is in meal_limit dict before approval; amount must be ≤ limit.

### G2: Efficient Duplicate Detection
Use a set for O(1) lookup performance:
- Build set once from earlier_claims
- Each duplicate check is a single set membership test
- Performance stays constant as claim count grows

**Enforcement:** Code constructs a set of (normalized_vendor, date) tuples before checking.

### G3: Duplicate Takes Precedence
If a claim is both a duplicate and late, refuse under FIN-008:
- FIN-008 is the more serious reason (potential fraud)
- Both checks are recorded, but decided_by is "FIN-008"

**Enforcement:** Decision logic checks duplicate result before deadline result.

## How Requirements Will Be Tested

1. **Unit tests**: 11 tests in tests/test_module4.py verify each rule and edge case
2. **Full workflow**: File receipt RC-14.png as E012, should be approved with AUTO-001
3. **Compliance**: uv run check.py passes all checks
4. **Earlier modules**: uv run pytest passes all tests including previous modules

## Success Criteria

- All 11 tests in test_module4.py pass
- All earlier module tests still pass  
- Filing RC-14.png as E012 results in "Approved automatically (AUTO-001)"
- check.py passes every line
- Code is readable and each rule is clearly separated

