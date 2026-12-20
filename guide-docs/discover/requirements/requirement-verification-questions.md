# Requirement Verification Questions - Module 5

Before writing the requirements, I need to clarify these design decisions:

## Question 1: Is a link valid at the exact moment it expires?
**Options:**
- A) No: at or after the expiry it is expired [X] *Recommended*
- B) Yes: exactly at the expiry is still valid
- C) Use a grace period of a few minutes
- D) Other (please describe)

**Rationale:** The docstring for check_token says "now is at or after the expiry" for expired status. This means >= not >.

[Answer]:

---

## Question 2: If a token is both badly formed and expired, which error wins?
**Options:**
- A) Invalid wins: check the form and signature before checking expiry [X] *Recommended*
- B) Expired wins: check expiry first
- C) Return both errors
- D) Other (please describe)

**Rationale:** Security best practice is to validate format and signature first. The signature must be compared using hmac.compare_digest, never ==, to avoid timing attacks that could reveal how much of a forged signature matched.

[Answer]:

---

## Question 3: Must the claim ID look like EXP- followed by digits?
**Options:**
- A) Yes: EXP-\d+ pattern [X] *Recommended*
- B) Any non-empty string is fine
- C) Just check it's not empty
- D) Other (please describe)

**Rationale:** The test shows tokens with "EXP-0035" and "EXP-0036", and the docstring says "claim IDs look like EXP-0035".

[Answer]:

---

## Question 4: What about an empty token?
**Options:**
- A) Return ('invalid', '', '') [X] *Recommended*
- B) Raise an exception
- C) Return ('expired', '', '')
- D) Other (please describe)

**Rationale:** The test explicitly checks empty string and expects ('invalid', '', '').

[Answer]:

---

## Question 5: What happens to the transaction when the claim isn't waiting?
**Options:**
- A) record_decision() does one UPDATE with WHERE claim_id = ? AND status = 'manager_review', returns False if row count is 0. No separate read first. approvals.py commits; record_decision() doesn't. [X] *Recommended*
- B) Read the status first, then update if it's manager_review
- C) Try to update and catch the exception
- D) Other (please describe)

**Rationale:** This is the "first click wins" pattern. Two clicks arriving at the same moment could both pass a separate read, but only one UPDATE can change a row from manager_review to approved/rejected. The WHERE clause ensures atomicity.

[Answer]:

---

## Question 6: Should we add our own extra tests?
**Options:**
- A) No, the locked tests are enough. The secret key stays in data/approval.key and is never printed, logged or committed. [X] *Recommended*
- B) Yes, add extra edge case tests
- C) Replace some of the locked tests
- D) Other (please describe)

**Rationale:** The guide explicitly says the tests are locked and to add extra tests only in a new file if desired. The key security requirement is that data/approval.key must never be exposed.

[Answer]:

---

## Additional Question: What does check_token() return for an expired link?
**Options:**
- A) ('expired', claim_id, decision) - return the parsed values [X] *Recommended*
- B) ('expired', '', '') - return empty strings like invalid
- C) Raise an exception
- D) Other (please describe)

**Rationale:** The test shows that an expired token should return ('expired', 'EXP-0035', 'reject') - it returns the claim ID and decision even though the link is expired, unlike invalid which returns empty strings.

[Answer]:

---

## Assumptions

Based on the docstrings, tests, and given files, I'm assuming:

1. **HMAC-SHA256 signature**: Use Python's hmac module with hashlib.sha256, output as 64-character lowercase hexadecimal
2. **Token format**: "claim_id.decision.expires_at.signature" with exactly 3 dots
3. **Signature scope**: Sign the first three parts joined by dots: "claim_id.decision.expires_at"
4. **Constant-time comparison**: Always use hmac.compare_digest() to compare signatures, never ==
5. **Atomic "first click wins"**: One UPDATE with WHERE clause including status = 'manager_review'
6. **No commit in record_decision()**: approvals.py manages the transaction
7. **Key security**: The key in data/approval.key is never printed, logged, opened by our code, or committed to git

Please confirm these assumptions or correct any that are wrong.
