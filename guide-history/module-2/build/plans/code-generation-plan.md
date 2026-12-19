# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Extract rule_id (group 1) and title (group 2) from each match
- [x] Store match positions (start and end) to calculate text boundaries
- [x] For each rule, slice text from end of heading to start of next heading (or end of file)
- [x] Strip leading/trailing whitespace from each rule's text
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: rule_id, title, text, full_content

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question's embedding vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results from the query response (ids, distances, metadatas)
- [x] For each result, build a passage dict with metadata fields (rule_id, title, text, source)
- [x] Calculate score as `max(0, min(1, 1 - distance))` for each passage
- [x] Add score to each passage dict
- [x] Return the list of passages (already ordered best-first by Chroma)

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Filter extracted IDs to keep only those in the valid set
- [x] Preserve first-occurrence order and deduplicate
- [x] Return the filtered list of rule IDs

### Step 4: Run tests and verify
- [x] Run `uv run pytest tests/test_module2.py -v` - all tests pass (except live test skipped)
- [x] Run `uv run build_index.py` - ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - no citation for FIN-099
- [x] Run `uv run check.py` - 6/8 checks pass (2 failures are optional LANGSMITH_API_KEY)

## Technical Details

### For `split_into_rules()`:
- Use `re.finditer()` to get both the matched text and positions
- Each match object has `.start()`, `.end()`, `.group(1)`, `.group(2)`
- Text boundaries: from one match's `.end()` to the next match's `.start()`
- For the last rule: from its match's `.end()` to `len(text)`

### For `search()`:
- Chroma's `query()` returns a dict with keys: 'ids', 'distances', 'metadatas', 'documents'
- Each is a list of lists: `[[result1, result2, ...]]` (outer list is for multiple queries)
- Need to access `[0]` to get the first (and only) query's results
- Metadata already has rule_id, title, text, source from indexing

### For `found_rule_ids()`:
- `RULE_ID.findall()` returns all matches as a list
- Use a dict or seen set to track which IDs we've already included (for deduplication)
- Preserve order by iterating through the findall results in sequence
