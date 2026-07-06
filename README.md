# Ingesting-Agent-Traces-with-dlthub
Ingesting Agent Traces with dlthub webinar hands on

## Load Copilot logs to DuckDB

This project includes a small `dlt` pipeline that reads `data/copilot-chat.log`, converts each line into JSON-friendly records, and loads them into a local DuckDB database at `data/copilot_logs.duckdb`.

Run it with:

```bash
uv run python main.py
```

You can inspect the loaded data with DuckDB, for example:

```bash
uv run python - <<'PY'
import duckdb
conn = duckdb.connect('data/copilot_logs.duckdb')
print(conn.execute("SELECT COUNT(*) FROM copilot_chat_data.copilot_chat_logs").fetchone())
PY
```
