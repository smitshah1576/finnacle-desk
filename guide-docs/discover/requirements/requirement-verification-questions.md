# Requirement Verification Questions - Module 4

Before writing the requirements, I need to clarify these design decisions:

## Question 1: How is the claim's age calculated?
**Options:**
- A) Count from expense_date to today: 30 days passes, 31 days fails [X] *Recommended*
- B) Count from submission date instead of expense date
- C) Use calendar months rather than day count
- D) Other (please describe)

**Rationale:** The docstring says "at most max_age_days old" and the test shows expense_date "2026-11-09" on TODAY 2026-12-09 (30 days) passes, while "2026-11-08" (31 days) fails. This confirms we subtract dates directly.

[Answer]:
A
---

## Question 2: How are vendor names compared for duplicate detection?
**Options:**
- A) Exact string match only
- B) Normalize to uppercase and strip extra spaces, then compare [X] *Recommended*
- C) Use fuzzy matching with similarity score
- D) Other (please describe)

**Rationale:** The docstring says "ignoring capitals and extra spaces" and shows "Cafe  Aroma" matching "CAFE AROMA". The test confirms "Cafe  Aroma " (with trailing space) matches "CAFE AROMA". A set of (normalized_vendor, date) pairs makes each lookup O(1).

[Answer]:
A
---

## Question 3: Should all three rules always be checked?
**Options:**
- A) Yes, always check all three and record all results [X] *Recommended*
- B) Stop at the first failure
- C) Only check rules relevant to the claim type
- D) Other (please describe)

**Rationale:** The return value includes "checks": a list of all three checks. If a claim is both duplicate and late, we need both failures recorded, but decided_by should be "FIN-008" (duplicate wins).

[Answer]:
A
---

## Question 4: When does a claim go to manager review versus approval?
**Options:**
- A) Over limit or unknown grade → manager_review; at or under limit → approved [X] *Recommended*
- B) Everything uncertain goes to approval
- C) Unknown grades are rejected
- D) Other (please describe)

**Rationale:** The docstring says "anything not clearly fine goes to a person, never to approval" and "a claim exactly at the limit passes, one rupee over goes to the manager". Test confirms amount=2500 (exactly at grade 3 limit) → approved, amount=2501 → manager_review. Unknown grade → manager_review.

[Answer]:
A
---

## Question 5: What should each check's "checked" field contain?
**Options:**
- A) Plain English description of what was compared, with amounts formatted [X] *Recommended*
- B) Just the values being compared
- C) Technical details like variable names
- D) Other (please describe)

**Rationale:** The test verifies that check["checked"] is a non-empty string. Looking at claim_decision.py's formatting (e.g., "₹1,200 against the grade 3 limit of ₹2,500"), our checks should be similarly readable for display to employees and managers.

[Answer]:
A
---

## Question 6: What is decided_by when all three rules pass?
**Options:**
- A) "AUTO-001" [X] *Recommended*
- B) "FIN-001,FIN-003,FIN-008" (list all rules)
- C) Empty string
- D) Other (please describe)

**Rationale:** The docstring explicitly states: 'decision: "approved" with decided_by "AUTO-001" only if all three rules pass'.

[Answer]:
A
---

## Assumptions

Based on the docstring, tests, and given files, I'm assuming:

1. **Pure function**: No file I/O, no database access, no clock - everything arrives as arguments
2. **Set-based duplicate detection**: Build a set once from earlier_claims for O(1) lookup per check
3. **Date comparison**: Compare as datetime.date objects, not strings
4. **Duplicate precedence**: If both duplicate (FIN-008) and late (FIN-003) fail, refuse with "FIN-008"
5. **Fail-safe**: Unknown grade with no meal_limit entry → manager_review, never approved
6. **All checks recorded**: Return all three checks regardless of outcome, each with rule_id, name, checked, passed

Please confirm these assumptions or correct any that are wrong.
