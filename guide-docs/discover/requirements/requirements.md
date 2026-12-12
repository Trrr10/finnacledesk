# Requirements: Module 2 - RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show only verified sources (rule IDs the search actually found), never citing made-up rules like FIN-099.

## Functional Requirements

### FR1: Split handbook into searchable rules
The system splits the handbook into 12 individual rules, each extracted as a passage with its rule ID (e.g., FIN-001), title (e.g., "Meals"), text (the rule's content), and full_content (formatted for embedding as "FIN-001 Meals\n\n{text}").

**How it works:** The function `split_into_rules()` uses regex to find headings like `### **FIN-001 Meals**`, then extracts the text from after the heading to before the next heading (or end of file). Leading and trailing whitespace is stripped.

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks we get 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" but not "FIN-003".

### FR2: Search by semantic similarity
Given a question, the system returns the TOP_K (5) most relevant handbook passages, ranked best-first by semantic similarity. Each passage includes its rule_id, title, text, source, and a score from 0 to 1.

**How it works:** The function `search()` embeds the question using Gemini (task type RETRIEVAL_QUERY), queries ChromaDB with cosine similarity, and converts distance to score using `score = max(0, min(1, 1 - distance))`. This clamps scores to [0, 1] where 1 means identical meaning.

**Test:** `test_the_closest_rule_comes_first()` verifies the fake embedder points to FIN-003 and it ranks first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` confirms descending score order and all required fields.

### FR3: Filter citations to verified rules only
The system shows as sources only the rule IDs that (a) Gemini mentions in its reply AND (b) the search actually found. Made-up IDs like FIN-099 never appear as citations.

**How it works:** The function `found_rule_ids()` uses regex to find all rule IDs in the reply (pattern `\b[A-Z]+-\d{3}\b`), filters to keep only those in the passages list, and returns them deduplicated in first-mention order.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 is filtered out even when Gemini mentions it. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms handler.py uses this function correctly to build citations.

## Guardrails

### G1: No invented rule IDs in citations
**What must never happen:** A citation listing a rule ID that the search didn't find (e.g., FIN-099 when only FIN-001 and FIN-003 were in search results).

**How code enforces it:** `found_rule_ids()` explicitly filters: `if passage['rule_id'] == found_id`. The handler passes this filtered list to build citations, so no unverified ID reaches the user.

**Consequence if violated:** Finance team cannot trust citations. Users might act on fake rules, causing compliance issues.

### G2: Score accuracy reflects semantic match
**What must never happen:** Scores outside [0, 1] or scores that don't represent similarity (e.g., higher score for worse match).

**How code enforces it:** Score calculation uses `max(0, min(1, 1 - distance))` to clamp values, and ChromaDB's cosine metric ensures lower distance = more similar. Results are sorted by score descending.

**Consequence if violated:** Users see unreliable confidence levels, undermining trust in the system's recommendations.

### G3: Preserve handbook structure in extraction
**What must never happen:** One rule's text includes the next rule's content, making passages incorrect or overlapping.

**How code enforces it:** Text extraction stops exactly at the next heading's regex match (before the `###`). Tests verify FIN-001 doesn't contain "FIN-003".

**Consequence if violated:** Embeddings encode multiple rules as one, breaking semantic search accuracy.

## Testing Summary

All requirements are verified by locked tests in `tests/test_module2.py`:
- Handbook splitting: 12 rules extracted correctly with proper boundaries
- Search ranking: Cosine similarity returns best matches first with scores in [0, 1]
- Citation filtering: Only search-verified rule IDs appear in final citations
- Integration: Handler produces verified citations and confidence levels

Success criteria include manual checks:
- `uv run build_index.py` outputs "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (and only rules it names)
- `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no FIN-099 citation
- `uv run check.py` passes all linting
