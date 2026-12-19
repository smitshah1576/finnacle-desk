# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**Function:** `split_into_rules(text: str) -> list[dict]`

**What changes:** Implement the function that currently raises `NotImplementedError`.

**Why:** Parse the cleaned handbook markdown to extract individual rules. Use the given `RULE_ID_PATTERN` to find all rule headings, then slice the text between consecutive headings to get each rule's content.

**How:**
1. Use `RULE_ID_PATTERN.finditer(text)` to find all matches with their positions
2. For each match, extract rule_id (group 1) and title (group 2)
3. Calculate text boundaries: from the end of one heading to the start of the next
4. Build the full_content string as `f"{rule_id} {title}\n\n{text}"`
5. Return a list of dicts with keys: rule_id, title, text, full_content

### 2. `handbook_search.py`
**Function:** `search(question: str) -> List[dict]`

**What changes:** Implement the function that currently raises `NotImplementedError`.

**Why:** Find the most relevant handbook passages for a given question using semantic search.

**How:**
1. Call `embed_question(question)` to get the question vector
2. Call `open_collection()` to get the Chroma collection
3. Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
4. For each result, build a dict with metadata fields plus score = `max(0, min(1, 1 - distance))`
5. Return the list of passage dicts, already ordered best-first by Chroma

### 3. `handbook_search.py`
**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**What changes:** Implement the function that currently raises `NotImplementedError`.

**Why:** Filter the rule IDs that Gemini mentions to only those that the search actually found, preventing hallucinated sources.

**How:**
1. Extract all rule IDs from the reply using `RULE_ID.findall(reply)`
2. Build a set of valid IDs from passages: `{p["rule_id"] for p in passages}`
3. Filter the extracted IDs to keep only valid ones, preserving first-occurrence order
4. Return the deduplicated list

## Tests to Run

### Unit tests (fake embedder, throwaway index)
```bash
uv run pytest tests/test_module2.py -v
```
Expected: All tests pass except the `@pytest.mark.live` test (skipped without RUN_LIVE=1).

### Build the real index
```bash
uv run build_index.py
```
Expected: Ends with "Rules indexed: 12"

### Integration test via CLI
```bash
uv run ask.py "What is my meal limit?" --as E012
```
Expected: Reply cites FIN-001, and citations list contains only FIN-001 (or other rules the reply actually mentions).

```bash
uv run ask.py "What does rule FIN-099 say?" --as E012
```
Expected: No citation shown for FIN-099 (since it doesn't exist in the handbook).

### Code quality checks
```bash
uv run check.py
```
Expected: All checks pass (no style violations, no type errors).

## What Will NOT Be Done

- **No changes to handler.py:** It already calls the search functions correctly
- **No changes to main.py or ui/:** The web interface already works with the handler
- **No changes to test_module2.py:** The tests are locked
- **No new embedding logic:** Using the given `embed_question()` function as-is
- **No Chroma configuration changes:** Using the existing collection setup
- **No changes to .env or keys:** All API key handling is already in place

## Work Estimate

**One unit of work:** Implement three small functions (~50 lines total), then verify with tests.

**Deliverable:** Three working functions that pass all tests and success criteria.
