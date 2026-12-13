# Code Generation Plan: Module 2 - RAG over the handbook

## Implementation Steps

### Step 1: Implement `split_into_rules()` in build_index.py
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings and their positions
- [x] Create empty list `rules = []` to collect results
- [x] Loop through matches with `enumerate()` to track position
- [x] For each match, extract `rule_id` from group 1 and `title` from group 2
- [x] Calculate text start position: match.end() (after the heading line)
- [x] Calculate text end position: next match's start, or len(text) for the last rule
- [x] Extract text slice and strip whitespace: `text[start:end].strip()`
- [x] Build `full_content = f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with keys: rule_id, title, text, full_content
- [x] Return the rules list

**Why:** `finditer()` gives us both the matched heading and its position, letting us extract text between headings. Converting matches to a list lets us peek at the next match's position.

### Step 2: Implement `search()` in handbook_search.py
- [x] Call `embedding = embed_question(question)` to vectorize the question
- [x] Call `collection = open_collection()` to get the ChromaDB collection
- [x] Query collection: `results = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract data from results: ids, distances, and metadatas (ChromaDB returns lists of lists)
- [x] Loop through results using `zip(ids[0], distances[0], metadatas[0])`
- [x] For each result, calculate score: `score = max(0.0, min(1.0, 1 - distance))`
- [x] Build passage dict: rule_id, title, text, source from metadata, plus score
- [x] Collect all passages into a list
- [x] Return the list (already in best-first order from ChromaDB)

**Why:** ChromaDB's query returns the closest vectors using cosine distance. We convert distance to similarity score (1 = identical, 0 = unrelated) and clamp to handle edge cases.

### Step 3: Implement `found_rule_ids()` in handbook_search.py
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from Gemini's reply
- [x] Build set of valid IDs: `passage_ids = {p["rule_id"] for p in passages}`
- [x] Create empty list `result = []` for deduplicated, ordered IDs
- [x] Loop through found IDs in order
- [x] For each ID, check if it's in `passage_ids` and not already in `result`
- [x] If both conditions true, append to result
- [x] Return result list

**Why:** This preserves the order Gemini first mentions each rule (important for citation order) while ensuring only search-verified IDs pass through. Using a set for passage_ids makes lookup fast.

### Step 4: Run tests
- [x] Execute `uv run pytest tests/test_module2.py -v`
- [x] Verify all non-live tests pass
- [x] Check test output shows 12 rules extracted, correct scoring, filtered IDs

### Step 5: Build the index
- [x] Execute `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Confirm chroma_data/ directory is created with collection

### Step 6: Test through CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response cites FIN-001
- [x] Check citations list contains only rules mentioned in reply
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations

### Step 7: Run linting
- [x] Execute `uv run check.py`
- [x] Verify all checks pass (formatting, imports, type hints)
- [x] Fix any issues reported

## Technical Notes

**RAG (Retrieval-Augmented Generation):** Instead of relying on what Gemini learned during training, we give it specific handbook passages with each question. This grounds answers in company policy.

**Embeddings:** Gemini converts text into vectors (lists of numbers) that capture meaning. Similar text gets similar vectors. We embed both rules and questions using the same model.

**Cosine similarity:** Measures angle between vectors. Distance 0 = same direction (identical meaning), distance 2 = opposite directions. We convert to 0-1 scores where higher = better match.

**ChromaDB:** A vector database that stores embeddings and finds nearest neighbors fast. The "cosine" space means it uses cosine distance for similarity.

**Task types:** RETRIEVAL_DOCUMENT for passages (what we're storing), RETRIEVAL_QUERY for questions (what we're searching for). This tells Gemini's embedder to optimize for search.
