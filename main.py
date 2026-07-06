from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import dlt

LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3}) \[(?P<level>[A-Za-z]+)\] (?P<message>.*)$"
)


def parse_log_line(raw_line: str, line_number: int) -> dict[str, Any]:
    """Convert a single log line into a JSON-friendly record."""
    line = raw_line.rstrip("\n")
    match = LOG_PATTERN.match(line)

    payload: dict[str, Any] = {
        "line_number": line_number,
        "source_file": "copilot-chat.log",
        "raw_line": line,
    }

    if match:
        payload.update(
            {
                "timestamp": match.group("timestamp"),
                "level": match.group("level").lower(),
                "message": match.group("message").strip(),
            }
        )
    else:
        payload.update(
            {
                "timestamp": None,
                "level": "unknown",
                "message": line,
            }
        )

    return {
        "line_number": line_number,
        "timestamp": payload["timestamp"],
        "level": payload["level"],
        "message": payload["message"],
        "raw_json": payload,
        "raw_json_text": json.dumps(payload, ensure_ascii=False),
    }


@dlt.resource(name="copilot_chat_logs", write_disposition="append")
def copilot_chat_logs() -> Any:
    """Yield one record per line from the Copilot log file."""
    project_root = Path(__file__).resolve().parent
    log_path = project_root / "data" / "copilot-chat.log"

    if not log_path.exists():
        raise FileNotFoundError(f"Log file not found: {log_path}")

    with log_path.open("r", encoding="utf-8") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            if raw_line.strip():
                yield parse_log_line(raw_line, line_number)


def run_pipeline() -> None:
    """Load the Copilot log into a local DuckDB database."""
    project_root = Path(__file__).resolve().parent
    db_path = project_root / "data" / "copilot_logs.duckdb"

    pipeline = dlt.pipeline(
        pipeline_name="copilot_chat_to_duckdb",
        destination="duckdb",
        dataset_name="copilot_chat_data",
    )

    load_info = pipeline.run(
        copilot_chat_logs(),
        table_name="copilot_chat_logs",
        credentials=str(db_path),
    )
    print(load_info)
    print(f"DuckDB database created at: {db_path}")


if __name__ == "__main__":
    run_pipeline()
