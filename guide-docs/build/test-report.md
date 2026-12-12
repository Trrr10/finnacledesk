# Test Report: Module 2 - RAG over the handbook

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** All tests passed

```
======================= 6 passed, 1 skipped in 10.15s =======================
```

**Analysis:** The 6 unit tests verify:
- Handbook splits into 12 rules with valid IDs
- Each rule has correct boundaries (FIN-001 contains "2,500" but not "FIN-003")
- Search returns closest passages first with scores > 0.99 for exact matches
- Passages are sorted descending by score
- Only rule IDs found in search passages are kept
- Made-up rule IDs like FIN-099 are filtered out

The 1 skipped test is the live integration test (requires RUN_LIVE=1).

## Index Building

**Command:** `uv run build_index.py`

**Result:** Success

```
  - Rules indexed: 12
```

**Analysis:** Successfully downloaded handbook, cleaned it, split into 12 rules, generated Gemini embeddings, and stored in ChromaDB with cosine similarity metric.

## CLI Testing

### Test 1: Real rule citation

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** Cites FIN-001 correctly

```json
{
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only...",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Analysis:** The reply mentions "FIN-001" three times, and only FIN-001 appears in citations. The search found it with 0.71 similarity score, marked as "verified" (≥ 0.7).

### Test 2: Fake rule rejection

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** No citation for FIN-099

```json
{
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Analysis:** FIN-099 does not exist in the handbook. The reply correctly states it's not in the passages, and no citations appear. Confidence is "unsure" because no verified rules were cited.

## Integration Testing

**Command:** `uv run check.py`

**Result:** All checks passed

```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Analysis:** 
- Web interface endpoints respond correctly
- POST /api/chat includes handbook search, returns reply, steps, usage, citations
- Gemini integration works
- LangSmith tracing configured
- Handbook index exists and loads

## Summary

All success criteria met:
1. ✓ Unit tests pass (6 passed, 1 skipped)
2. ✓ Build index outputs "Rules indexed: 12"
3. ✓ Meal limit question cites FIN-001 only
4. ✓ FIN-099 question shows no FIN-099 citation
5. ✓ All quality checks pass

The RAG system correctly:
- Splits handbook into 12 searchable rules
- Finds semantically similar passages using embeddings
- Filters citations to only search-verified rule IDs
- Prevents made-up rules from appearing as sources
