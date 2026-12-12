# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**What:** Implement `split_into_rules(text)` function  
**Why:** Parse the cleaned handbook markdown into individual rule passages for embedding

**Changes:**
- Use `RULE_ID_PATTERN` to find all rule headings (e.g., `### **FIN-001 Meals**`)
- Extract rule_id (group 1) and title (group 2) from each match
- Slice text between consecutive headings to get each rule's content
- Build dict with `rule_id`, `title`, `text`, and `full_content` for each rule
- Return list of 12 rule dicts in handbook order

### 2. `handbook_search.py` - `search()` function
**What:** Implement semantic search over the handbook index  
**Why:** Find the most relevant rules for a given question using vector similarity

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to access the Chroma index
- Query the collection with `query(query_embeddings=[vector], n_results=TOP_K)`
- Extract results from Chroma's response format (ids, distances, metadatas)
- Calculate score as `max(0.0, min(1.0, 1 - distance))` for each result
- Build list of passage dicts with rule_id, title, text, source, and score
- Return passages sorted best-first

### 3. `handbook_search.py` - `found_rule_ids()` function
**What:** Filter reply citations to only verified rule IDs  
**Why:** Prevent made-up rule IDs from appearing as sources

**Changes:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Build a set of rule IDs that the search actually found from `passages`
- Filter extracted IDs to only those in the found set
- Deduplicate while preserving first-occurrence order
- Return filtered list

## Tests to Write

No new test files needed. The module uses the locked test file `tests/test_module2.py` which already contains:
- `test_the_handbook_splits_into_its_12_rules()` - verifies split produces 12 rules
- `test_each_rule_has_its_id_title_and_text()` - verifies rule structure
- `test_the_closest_rule_comes_first()` - verifies search ordering
- `test_passages_are_best_first_with_all_their_fields()` - verifies passage format
- `test_only_rule_ids_the_search_found_are_kept()` - verifies ID filtering
- `test_a_made_up_rule_is_never_shown_as_a_source()` - verifies end-to-end behavior

We will verify with:
- `uv run pytest tests/test_module2.py` (unit tests)
- `uv run build_index.py` (should show "Rules indexed: 12")
- `uv run ask.py` commands (integration tests)
- `uv run check.py` (linting and formatting)

## What We Will Not Do

- Change the handbook download logic
- Modify the embedding generation (`embed_passages`, `embed_question`)
- Alter the Chroma storage logic in `build_index.py`
- Touch `open_collection()` helper
- Modify `handler.py`, `main.py`, or any UI code
- Change the locked test file `tests/test_module2.py`
- Update dependencies (chromadb stays at 1.5.9)
- Add new features beyond the three required functions

## Order of Work

1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run tests and verify all success criteria
