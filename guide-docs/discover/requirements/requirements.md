# Requirements - Module 2: RAG over the handbook

## Goal
Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The system must retrieve relevant handbook rules, pass them to Gemini as context, and show only verified sources so the Finance team can audit every answer.

## Functional Requirements

### FR1: Split handbook into searchable rules
The system splits the Finance handbook into individual rules, one passage per rule, extracting the rule ID (e.g., FIN-001), title (e.g., "Meals"), and full text from the heading to the next heading.

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` verify that the saved handbook produces exactly 12 rules, each with rule_id, title, text, and full_content fields.

### FR2: Find the closest handbook passages by meaning
Given a question, the system embeds it as a vector, searches the Chroma index for the TOP_K (5) closest rule passages using cosine similarity, and returns them best-first with a similarity score from 0 to 1.

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` verify that passages are sorted by decreasing score, scores are in [0, 1], and each passage contains all required fields (rule_id, title, text, source, score).

### FR3: Show only verified sources
The system extracts rule IDs mentioned in Gemini's reply, filters them to only those IDs that the search actually found, and returns them in the order the reply first mentions them. Made-up rule IDs (like FIN-099) never appear as sources.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` verify that if Gemini mentions FIN-099 (which doesn't exist) alongside FIN-001 (which the search found), only FIN-001 is shown as a citation.

## Guardrails

### G1: No rule text leakage between rules
When splitting the handbook, each rule's text must stop at the next heading, so FIN-001's text never includes FIN-003's content.

**How enforced:** `split_into_rules()` uses regex to find heading positions and slices text between consecutive headings. The test verifies FIN-003 does not appear in FIN-001's text.

### G2: Score stays in valid range
The similarity score must always be between 0.0 and 1.0, even with floating-point precision issues.

**How enforced:** After computing `1 - distance`, the code uses `max(0.0, min(1.0, score))` to clamp the result. The test checks `all(0.0 <= s <= 1.0 for s in scores)`.

### G3: Never show unverified sources
A rule ID that the search didn't find must never appear in the citations list, regardless of what Gemini says.

**How enforced:** `found_rule_ids()` uses regex to find all rule IDs in the reply, then filters them to only those present in the passages list by checking `p["rule_id"]` membership. The test explicitly checks that FIN-099 is excluded from citations.

### G4: No modification to given code
The given helpers (`download_handbook`, `clean_markdown`, `embed_passages`, `open_collection`, `embed_question`), the locked test file, and `handler.py` remain unchanged.

**How enforced:** Code review during generation plan. The checklist explicitly requires that only `split_into_rules()`, `search()`, and `found_rule_ids()` are implemented.

## Implementation Boundaries

**What we build:**
- `split_into_rules(text)` in `build_index.py`
- `search(question)` in `handbook_search.py`
- `found_rule_ids(reply, passages)` in `handbook_search.py`

**What we don't change:**
- Download and embedding logic in `build_index.py`
- Helper functions `open_collection()` and `embed_question()` in `handbook_search.py`
- Handler logic in `handler.py`
- UI code in `ui/`
- Locked test file `tests/test_module2.py`
- Pinned dependencies (chromadb==1.5.9)

## Success Criteria

1. All tests in `tests/test_module2.py` pass (live test skipped)
2. `uv run build_index.py` outputs "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. `uv run check.py` passes all checks
