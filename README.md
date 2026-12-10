# Ask-Your-Data: Text-to-SQL Analytics Copilot

Ask a business question in English -> validated SQL -> table, chart and a short insight.

## Run
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...        # needed for SQL generation
python src/build_db.py              # creates data/sales.db (synthetic star schema)
streamlit run src/app.py
python src/benchmark.py             # measures execution accuracy
```

## Architecture
question -> schema-aware prompt (+few-shot) -> LLM -> `guard.validate` (sqlglot: single SELECT only, auto LIMIT)
-> read-only SQLite connection -> on error, send error back to LLM (max 2 retries) -> table + Plotly chart + insight

## Safety layers
1. Prompt rules  2. SQL parsed and only one SELECT allowed  3. Read-only DB connection (`mode=ro`)  4. Row limit

## Improve it
- Swap in the Olist or Superstore dataset; update `SCHEMA_NOTES` in `llm.py`.
- Grow `data/benchmark.json` to ~40 questions; log failures; report accuracy before/after few-shot and retries.
- For big schemas, retrieve only relevant tables via embeddings before prompting.
