# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show only rules that the search actually found, never made-up rule IDs, so the finance team can verify every answer.

## Functional Requirements

### FR1: Split handbook into searchable rules
The handbook must be split into individual passages, one per rule. Each passage contains:
- **rule_id**: The rule identifier (e.g., FIN-001, AUTO-001)
- **title**: The rule's title (e.g., "Meals", "Submission deadline")
- **text**: The rule's content, from the end of its heading to the start of the next heading, with all formatting preserved
- **full_content**: The combined text that gets embedded: `"{rule_id} {title}\n\n{text}"`

**Test:** The handbook splits into exactly 12 rules, each with all four fields populated. Rule FIN-001's text includes "2,500" and stops before "FIN-003".

### FR2: Find similar passages by meaning
Given a question, find the TOP_K (5) most relevant handbook passages using semantic search. Each result includes:
- All metadata fields from the passage (rule_id, title, text, source)
- **score**: A similarity score from 0 to 1, where 1 means identical meaning and 0 means unrelated

The score is calculated as `max(0, min(1, 1 - cosine_distance))`, ensuring it stays in the valid range even if Chroma returns unexpected distances.

**Test:** The question "How many days do I have to claim?" returns FIN-003 as the top result with a score above 0.99. All passages are ordered best-first with valid scores.

### FR3: Extract only verified rule IDs
When Gemini's reply mentions rule IDs, return only those IDs that the search actually found, in the order they first appear in the reply. Each ID appears once, even if mentioned multiple times.

This prevents made-up rule IDs (like FIN-099) from being shown as sources. It's a plain Python filter using the `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b`) to find IDs in the reply, then checking each against the search results.

**Test:** If the reply says "Per FIN-099 and FIN-001, meals are covered" and the search found [FIN-001, FIN-003], the function returns ["FIN-001"] only.

## Guardrails

### G1: No hallucinated sources
A rule ID that the search didn't find must never appear in the citations list, even if Gemini mentions it in the reply. The `found_rule_ids()` function acts as a filter: only IDs present in the `passages` list are returned.

**Enforcement:** `found_rule_ids()` checks each extracted ID against `[p["rule_id"] for p in passages]` before including it. The test explicitly verifies that FIN-099 (not in search results) is excluded from citations.

### G2: Complete rule text only
Each rule's text must include everything between its heading and the next heading, so embeddings capture the full meaning. A rule must not "swallow" the next rule's content, nor should it be truncated early.

**Enforcement:** The splitting logic finds all rule headings, then slices text between consecutive positions. The test verifies FIN-001 stops before FIN-003.

### G3: Valid similarity scores
Scores must always be between 0 and 1, never negative or above 1, so the confidence calculation in the handler works correctly.

**Enforcement:** Use clamping: `max(0, min(1, 1 - distance))`. The test checks all returned scores satisfy `0.0 <= score <= 1.0`.

## How Requirements Are Tested

| Requirement | Test |
|-------------|------|
| FR1: Split into 12 rules | `test_the_handbook_splits_into_its_12_rules()` checks count and IDs |
| FR1: Each rule has all fields | `test_each_rule_has_its_id_title_and_text()` verifies FIN-001's structure |
| FR2: Best match comes first | `test_the_closest_rule_comes_first()` checks FIN-003 is top result with score > 0.99 |
| FR2: All passages have scores | `test_passages_are_best_first_with_all_their_fields()` checks ordering and fields |
| FR3: Only real IDs kept | `test_only_rule_ids_the_search_found_are_kept()` filters FIN-099 |
| G1: No made-up sources | `test_a_made_up_rule_is_never_shown_as_a_source()` end-to-end check |
| G2: Complete text | `test_each_rule_has_its_id_title_and_text()` checks boundaries |
| G3: Valid scores | `test_passages_are_best_first_with_all_their_fields()` validates range |

Additionally, the success criteria require:
- `uv run build_index.py` ends with "Rules indexed: 12" (FR1)
- `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (FR2, FR3, G1)
- `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099 (G1)
