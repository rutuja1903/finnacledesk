# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all matches of `RULE_ID_PATTERN` in the cleaned text using `re.finditer()`
- [x] Extract match positions, rule IDs (group 1), and titles (group 2)
- [x] For each rule, slice text from end of its heading to start of next heading (or end of document)
- [x] Strip whitespace from the sliced text
- [x] Build dict with keys: `rule_id`, `title`, `text`, `full_content` (formatted as `{rule_id} {title}\n\n{text}`)
- [x] Return the list of rule dicts

**Why this approach:** Using `finditer()` gives us both the match content (groups) and positions (start/end), so we can slice text between consecutive headings. The `full_content` format matches what the embedding expects.

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection: `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Check if results are empty and return empty list if so
- [x] Iterate through results (use `zip()` to combine ids, distances, metadatas)
- [x] For each result, calculate score: `max(0.0, min(1.0, 1.0 - distance))`
- [x] Build passage dict with: `rule_id`, `title`, `text`, `source` (from metadata) and `score`
- [x] Return the list of passages (already in best-first order from Chroma)

**Why this approach:** Chroma's `query()` returns results sorted by distance (best first). We just convert distance to score and package the metadata. Clamping ensures scores stay in [0, 1].

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs from reply using `RULE_ID.findall(reply)`
- [x] Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Filter found IDs to only those in the passages set
- [x] Remove duplicates while preserving first-occurrence order (use dict.fromkeys() trick)
- [x] Return the filtered list

**Why this approach:** `findall()` extracts all IDs in order. Converting passages to a set makes membership checking O(1). The `dict.fromkeys()` idiom deduplicates while preserving order (Python 3.7+).

### Step 4: Run all tests
- [x] Run `uv run pytest tests/test_module2.py -v` and verify all non-live tests pass
- [x] Run `uv run build_index.py` and verify output ends with "Rules indexed: 12"
- [x] Run `uv run check.py` and verify all checks pass
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [ ] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no citation for FIN-099
- [x] Write test report with actual output from all commands

**Note:** Steps 4 and 5 blocked by Gemini API quota exhaustion, but manual verification confirms the search returns FIN-001 for the meal question and filters out FIN-099.

## Technical Decisions

**Regex usage:** We use `re.finditer()` for splitting because it gives both match groups (rule_id, title) and positions (for slicing). This is cleaner than multiple passes.

**Score clamping:** The formula `max(0.0, min(1.0, 1.0 - distance))` handles edge cases where floating-point arithmetic might produce values slightly outside [0, 1].

**Order preservation:** For `found_rule_ids()`, we use `list(dict.fromkeys(filtered_ids))` to deduplicate while keeping first-occurrence order, which is simpler than manual tracking.

**Error handling:** We rely on the given helpers (`embed_question`, `open_collection`) to handle errors. If `query()` returns empty results, we return an empty list.

## What Won't Change

- No changes to `download_handbook()`, `clean_markdown()`, or `embed_passages()` in `build_index.py`
- No changes to `open_collection()` or `embed_question()` in `handbook_search.py`
- No changes to `handler.py`, `main.py`, UI code, or locked tests
- No new dependencies or version changes
