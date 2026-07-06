import marimo as mo
import duckdb
from pathlib import Path

app = mo.App()


@app.cell
def __():
    import marimo as mo
    import duckdb
    from pathlib import Path

    return duckdb, mo, Path


@app.cell
def __(Path, duckdb):
    db_path = Path("data/copilot_logs.duckdb")
    if not db_path.exists():
        raise FileNotFoundError(f"DuckDB file not found: {db_path}")

    conn = duckdb.connect(str(db_path))
    return db_path, conn


@app.cell
def __(conn, db_path, mo):
    total_rows = conn.execute(
        "SELECT COUNT(*) FROM copilot_chat_data.copilot_chat_logs"
    ).fetchone()[0]

    level_rows = conn.execute(
        """
        SELECT level, COUNT(*) AS count
        FROM copilot_chat_data.copilot_chat_logs
        GROUP BY level
        ORDER BY count DESC
        """
    ).fetchall()

    summary_rows = [
        {"level": level, "count": count}
        for level, count in level_rows
    ]

    heading = mo.md(
        "# Copilot log report\n\n"
        f"This report summarizes the ingested Copilot log data from `{db_path}`."
    )

    metrics = mo.vstack(
        [
            mo.stat(value=total_rows, label="Total log lines"),
            mo.stat(value=len(summary_rows), label="Levels seen"),
        ]
    )

    return heading, metrics, summary_rows


@app.cell
def __(mo, summary_rows):
    level_options = [row["level"] for row in summary_rows]
    level_selector = mo.ui.dropdown(
        options=level_options,
        value=level_options[0] if level_options else None,
        label="Filter by level",
    )
    return level_options, level_selector


@app.cell
def __(conn, level_selector, mo):
    selected_level = level_selector.value

    if selected_level:
        rows = conn.execute(
            """
            SELECT line_number, timestamp, level, message
            FROM copilot_chat_data.copilot_chat_logs
            WHERE level = ?
            ORDER BY line_number
            """,
            [selected_level],
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT line_number, timestamp, level, message
            FROM copilot_chat_data.copilot_chat_logs
            ORDER BY line_number
            """
        ).fetchall()

    table_rows = [
        {
            "line_number": line_number,
            "timestamp": timestamp,
            "level": level,
            "message": message,
        }
        for line_number, timestamp, level, message in rows
    ]

    table = mo.ui.table(table_rows)
    return table, table_rows


@app.cell
def __(heading, level_selector, metrics, mo, summary_rows, table):
    summary_table = mo.ui.table(summary_rows)
    return mo.vstack([heading, metrics, level_selector, summary_table, table])


if __name__ == "__main__":
    app.run()
