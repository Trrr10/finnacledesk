# Requirement Verification Questions - Module 2

## Question 1: Handling whitespace in rule text
When extracting a rule's text (from heading end to next heading start), should we:
- **A) Strip leading/trailing whitespace only** (recommended)
- B) Normalize all internal whitespace to single spaces
- C) Keep all whitespace exactly as found
- D) Other (please describe)

**Recommendation:** A - Strip leading/trailing whitespace only. This keeps the text clean for embedding while preserving the original structure (bullet points, line breaks) that might be meaningful.

[Answer]:A

---

## Question 2: Score boundary handling
When calculating score as `1 - distance`, if distance is somehow > 1 (edge case), should we:
- **A) Clamp the score to [0, 1] using max(0, min(1, score))** (recommended)
- B) Raise an error
- C) Return the negative score as-is
- D) Other (please describe)

**Recommendation:** A - Clamping ensures scores stay in the documented 0-1 range even if Chroma returns unexpected values, making the system more robust.

[Answer]: A

---

## Question 3: Rule ID matching strictness
When finding rule IDs in Gemini's reply, should we:
- **A) Match only exact uppercase IDs like FIN-001, case-sensitive** (recommended)
- B) Match case-insensitively (fin-001 would match)
- C) Allow partial matches (FIN-01 would match)
- D) Other (please describe)

**Recommendation:** A - The handbook and tests use uppercase IDs exclusively. Case-sensitive matching prevents false positives and matches the professional tone.

[Answer]: A

---

## Question 4: Empty search results
If ChromaDB returns fewer than TOP_K results (or none), should `search()`:
- **A) Return whatever results exist (empty list if none)** (recommended)
- B) Raise an error
- C) Return a default message passage
- D) Other (please describe)

**Recommendation:** A - The handler already handles empty passages gracefully by falling back to general Gemini responses. No results is a valid state.

[Answer]: A

---

## Question 5: Duplicate rule IDs in reply
If Gemini mentions FIN-001 multiple times in its reply, should `found_rule_ids()`:
- **A) Return FIN-001 only once, at its first mention position** (recommended)
- B) Return FIN-001 multiple times
- C) Count mentions and sort by frequency
- D) Other (please describe)

**Recommendation:** A - Citations are a set of unique sources. The "first mention order" preserves which rules were most important to the answer.

[Answer]: A

---

## Assumptions

1. **The handbook format is stable**: All rules follow the pattern `### **RULE-ID Title**` with no variations in heading level or asterisks.

2. **ChromaDB distance metric is cosine**: The given code creates the collection with `"hnsw:space": "cosine"`, so distance values will be in [0, 2] where 0 = identical.

3. **TOP_K is sufficient**: The constant TOP_K=5 provides enough context for Gemini without overwhelming the prompt.

4. **Rule IDs are globally unique**: No two rules share the same ID across the handbook.

5. **The RULE_ID_PATTERN is complete**: The given regex `r'\b[A-Z]+-\d{3}\b'` in handbook_search.py matches all valid rule IDs.
