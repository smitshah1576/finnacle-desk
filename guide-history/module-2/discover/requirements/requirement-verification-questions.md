# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should it include everything between the rule's heading and the next heading, including bullet points, quoted blocks (marked with `>`), and blank lines?

**Options:**
A. Yes, include everything between headings, preserving formatting
B. Strip all quote markers (`>`) and normalize whitespace
C. Keep only paragraph text, skip lists and quoted blocks
D. Other (please describe)

**Recommended:** A - The full text between headings gives the search the complete rule content.

[Answer]: 
A
---

## Question 2: Score clamping
Chroma returns cosine distances. The score should be 1 - distance, clamped to [0, 1]. Should we handle cases where distance might be negative or greater than 1?

**Options:**
A. Yes, use `max(0, min(1, 1 - distance))` to ensure score is always in [0, 1]
B. No, trust that Chroma always returns valid distances in [0, 1]
C. Raise an error if distance is outside [0, 1]
D. Other (please describe)

**Recommended:** A - Defensive programming ensures scores are always valid, even if Chroma's behavior changes.

[Answer]: 
A
---

## Question 3: Rule ID extraction order
When extracting rule IDs from the reply, should we preserve the exact first occurrence order, or sort them in any way?

**Options:**
A. Preserve the exact order they first appear in the reply text
B. Sort them alphabetically (AUTO-001, FIN-001, FIN-003, etc.)
C. Sort them by their search score (highest scoring passage first)
D. Other (please describe)

**Recommended:** A - The reply's order reflects how Gemini structured the answer, which may be meaningful to the user.

[Answer]: 
A
---

## Question 4: Handling section headings
The handbook has section headings like "## **Expense rules**" and "## **Who approves a claim**". Should these be treated specially?

**Options:**
A. Ignore them completely; only rules with the pattern "### **[A-Z]+-\d{3}" are extracted
B. Include them as part of the following rule's text
C. Create separate entries for section headings
D. Other (please describe)

**Recommended:** A - The RULE_ID_PATTERN only matches level-3 headings with rule IDs, so section headings are naturally excluded.

[Answer]: 
A
---

## Question 5: Empty or malformed rules
If the regex finds a rule heading but there's no text before the next heading (or end of file), what should we do?

**Options:**
A. Include the rule with empty text (empty string)
B. Skip rules with no text content
C. Raise an error to alert about data quality issues
D. Other (please describe)

**Recommended:** A - Include it with empty text so the index count matches the handbook structure; the tests expect 12 rules.

[Answer]: 
A
---

## Question 6: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "Per FIN-001... and later FIN-001 also says..."), should it appear once or multiple times in the returned list?

**Options:**
A. Each rule ID appears only once, at its first mention
B. Each rule ID can appear multiple times if mentioned multiple times
C. Deduplicate but preserve first occurrence order
D. Other (please describe)

**Recommended:** A - Each unique rule ID should appear only once, since we're building a list of sources cited. Option A and C are effectively the same.

[Answer]: 
A
---

## Assumptions

Based on the code I've read and the module prompt, I'm making these assumptions:

1. **Handbook structure is consistent:** All rules follow the pattern `### **RULE-ID Title**` and are properly formatted.

2. **RULE_ID_PATTERN is correct:** The given pattern `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'` correctly captures rule IDs and titles from the cleaned handbook.

3. **Chroma collection configuration:** The collection uses cosine distance (as specified in `build_index.py`), so distances are in the range [0, 2], with 0 being identical vectors.

4. **TOP_K is sufficient:** Returning 5 passages is enough for most questions. The handler passes all returned passages to Gemini.

5. **Case sensitivity:** Rule IDs are always uppercase (FIN-001, AUTO-001, etc.) and the regex pattern is case-sensitive.

6. **No partial matches:** `found_rule_ids()` should use `\b` word boundaries or the given `RULE_ID` pattern to avoid matching partial IDs like "FIN-01" or "XFIN-001".

Please confirm these assumptions or let me know if any need adjustment.
