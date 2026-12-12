# Execution Plan: Module 2 - RAG over the handbook

## Overview
Implement three functions to enable retrieval-augmented generation (RAG): splitting the handbook into searchable rules, searching by semantic similarity, and filtering citations to verified sources only.

## Files to Change

### 1. `build_index.py` - Split handbook into rules
**Function:** `split_into_rules(text: str) -> list[dict]`

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- For each heading, extract rule_id and title from regex groups
- Extract text from end of heading to start of next heading (or end of file)
- Strip leading/trailing whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Why:** This creates the 12 searchable passages that will be embedded and stored in ChromaDB. Each passage represents one complete rule from the handbook.

### 2. `handbook_search.py` - Search for relevant passages
**Function:** `search(question: str) -> List[dict]`

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection with the vector, requesting TOP_K results
- For each result, calculate score as `max(0, min(1, 1 - distance))`
- Build result dicts with rule_id, title, text, source (from metadata) and score
- Return list sorted by score descending (best first)

**Why:** This finds the handbook passages most semantically similar to the user's question, using the same embedding model (Gemini) for both passages and questions.

### 3. `handbook_search.py` - Filter to verified citations
**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**Changes:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in Gemini's reply
- Build a set of passage rule IDs for fast lookup
- Iterate through found IDs in order, keeping only those in the passage set
- Deduplicate while preserving first-mention order
- Return filtered list

**Why:** This prevents made-up rule IDs (like FIN-099) from appearing as sources. Only rules the search actually found can be cited.

## Tests to Write
No new tests required. All functionality is verified by the locked tests in `tests/test_module2.py`:
- `test_the_handbook_splits_into_its_12_rules()`
- `test_each_rule_has_its_id_title_and_text()`
- `test_the_closest_rule_comes_first()`
- `test_passages_are_best_first_with_all_their_fields()`
- `test_only_rule_ids_the_search_found_are_kept()`
- `test_a_made_up_rule_is_never_shown_as_a_source()`

## What We Will Not Do
- Change the download or cleaning logic in `build_index.py`
- Change the embedding logic (it uses `types.Content` and task type RETRIEVAL_DOCUMENT)
- Modify `handler.py`, `main.py`, or the UI
- Change ChromaDB settings or the collection structure
- Add user stories (not required for this module)
- Implement conversation history or multi-turn search
- Add caching or optimization beyond what's given

## Verification Steps
1. Run `uv run pytest tests/test_module2.py` - all tests pass
2. Run `uv run build_index.py` - outputs "Rules indexed: 12"
3. Run `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
4. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - no FIN-099 citation
5. Run `uv run check.py` - all checks pass
