import contextlib
import csv
import io
from pathlib import Path
from typing import Any

from src.utils import (
    load_neo4j_config,
    mask_password,
    test_neo4j_connection,
    validate_config,
)
from run_assignment import (
    ASSIGNMENT_QUERY_FILES,
    DEFAULT_IFC_PATH,
    DEFAULT_QUERIES_DIR,
    DEFAULT_RESULTS_DIR,
    DEFAULT_RULES_PATH,
    run_assignment_workflow,
)

BASE_DIR = Path(__file__).resolve().parent.parent
ASSIGNMENT_SOLUTION_PATH = BASE_DIR / "docs" / "assignment_solution.md"


def get_connection_overview() -> dict[str, str | bool | None]:
    uri, username, password = load_neo4j_config()
    return {
        "uri": uri,
        "username": username,
        "masked_password": mask_password(password),
        "is_valid": validate_config(uri, username, password),
    }


def verify_connection() -> dict[str, str]:
    uri, username, password = load_neo4j_config()
    if not validate_config(uri, username, password):
        raise ValueError(
            "Missing Neo4j config in .env (NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD)"
        )
    return test_neo4j_connection(uri, username, password)


def run_assignment_from_ui(skip_import: bool, clear_db: bool) -> None:
    run_assignment_workflow(
        ifc_path=BASE_DIR / DEFAULT_IFC_PATH,
        output_dir=BASE_DIR / DEFAULT_RESULTS_DIR,
        clear_db=clear_db,
        skip_import=skip_import,
        query_names=None,
        rules_path=BASE_DIR / DEFAULT_RULES_PATH,
    )


def run_assignment_with_logs(skip_import: bool, clear_db: bool) -> str:
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        run_assignment_from_ui(skip_import=skip_import, clear_db=clear_db)
    return buffer.getvalue().strip()


def read_assignment_solution() -> str:
    if not ASSIGNMENT_SOLUTION_PATH.exists():
        return "# Assignment Solution\n\nFile not found: docs/assignment_solution.md"
    return ASSIGNMENT_SOLUTION_PATH.read_text(encoding="utf-8")


def read_manifest() -> str:
    manifest_path = BASE_DIR / DEFAULT_RESULTS_DIR / "manifest.md"
    if not manifest_path.exists():
        return "Manifest not found. Run the assignment workflow first."
    return manifest_path.read_text(encoding="utf-8")


def _read_csv_rows(csv_path: Path) -> tuple[list[str], list[dict[str, Any]]]:
    if not csv_path.exists():
        return [], []

    with csv_path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        return reader.fieldnames or [], list(reader)


def get_query_result_views() -> list[dict[str, Any]]:
    results_dir = BASE_DIR / DEFAULT_RESULTS_DIR
    query_views: list[dict[str, Any]] = []

    for query_name in ASSIGNMENT_QUERY_FILES:
        cypher_path = DEFAULT_QUERIES_DIR / f"{query_name}.cypher"
        csv_path = results_dir / f"{query_name}.csv"
        columns, rows = _read_csv_rows(csv_path)

        query_views.append(
            {
                "query_name": query_name,
                "cypher": (
                    cypher_path.read_text(encoding="utf-8")
                    if cypher_path.exists()
                    else f"Query file not found: {cypher_path.as_posix()}"
                ),
                "csv_path": csv_path.as_posix(),
                "columns": columns,
                "rows": rows,
                "row_count": len(rows),
                "has_csv": csv_path.exists(),
            }
        )

    return query_views
