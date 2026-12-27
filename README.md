# Care Deadline Extractor

Finds deadlines in a child's care documents (school plan, clinic note, school email, insurance letter) and lists each one with its source. Anything uncertain is marked `REVIEW` instead of guessed.

Runs locally with Ollama, so documents never leave your machine. Built from scratch in Python, without LangChain or LlamaIndex.

## How it works

```
documents -> chunk -> find candidates (regex) -> extract (LLM) -> resolve dates -> verify -> dedupe -> evaluate
```

1. **Chunk:** split on headings and labels, keeping the document title, section and date.
2. **Find candidates:** keep chunks containing a date or a phrase like "6 weeks".
3. **Extract:** `llama3.2:3b` reads one chunk at a time and returns JSON matching a Pydantic schema.
4. **Resolve dates:** the model reports a number of days; Python does the calendar arithmetic.
5. **Verify:** flag a deadline if its quote isn't in the chunk, or its date can't be traced to the text.
6. **Dedupe:** merge deadlines that share a date and keep every source.

`search_fns.py` also has hybrid search (embeddings + BM25, merged with Reciprocal Rank Fusion, then reranked). The extractor doesn't use it yet.

## Run it

Needs Python 3.10+ and [Ollama](https://ollama.com) running.

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text
pip install ollama pydantic
python main.py
```

## Results

Measured on 4 short fictional documents with 10 hand-labelled deadlines. The prompt was tuned on these same documents, so expect lower scores on new ones.

| Metric | Score |
|---|---|
| Recall | 8/10 |
| Precision, all rows | 8/11 |
| Precision, unflagged rows | 7/7 |

## Known limitations

- Misses month-only deadlines such as "By March 2027".
- Finds the insurance policy's end date but leaves the date blank and flags it.
- Merges by date alone, so two different deadlines on the same day become one row.
- No retry when the model returns invalid JSON.
- Prompt-injection and missing-section tests are not written yet.

## Files

| File | Purpose |
|---|---|
| `main.py` | Extraction pipeline and evaluation |
| `vc_store.py` | Chunking and index |
| `search_fns.py` | Hybrid search and reranking |
| `tokenizer.py` | Tokenizer and embeddings |
| `docs.py` | Fictional documents and expected deadlines |