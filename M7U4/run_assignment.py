import argparse
import csv
import json
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from neo4j import GraphDatabase

from ifc_graph import save_to_neo4j, filter_physical_elements
from ifc_graph.query_loader import QueryLoader
from src.utils import load_neo4j_config

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_IFC_PATH = Path("models/Sample_IFC4.3_ARCH.ifc")
DEFAULT_RESULTS_DIR = Path("docs/results")
DEFAULT_RULES_PATH = Path("config/quality_rules.json")
DEFAULT_QUERIES_DIR = BASE_DIR / "src" / "cypher_queries"

ASSIGNMENT_QUERY_FILES = [
    "q01_elements_without_property_sets",
    "q02_doors_missing_fire_rating",
    "q03_elements_without_storey_assignment",
    "q04_spaces_missing_name_or_number",
    "q05_expected_property_with_empty_value",
    "q06_element_categories_with_most_incomplete_data",
    "q07_possible_duplicates_by_id_name_classification",
    "q08_properties_outside_permitted_set",
]


@dataclass
class QueryExecutionResult:
    query_name: str
    csv_path: str
    row_count: int
    columns: list[str]


def _write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def _load_quality_rules(rules_path: Path) -> dict[str, Any]:
    if not rules_path.exists():
        raise FileNotFoundError(f"Rules file not found: {rules_path.as_posix()}")

    with rules_path.open("r", encoding="utf-8") as rules_file:
        rules = json.load(rules_file)

    if not isinstance(rules, dict):
        raise ValueError("Rules file must contain a top-level JSON object")

    return rules


def _run_query(
    driver,
    query_loader: QueryLoader,
    query_name: str,
    output_dir: Path,
    query_params: dict[str, Any] | None = None,
) -> QueryExecutionResult:
    query = query_loader.load(query_name)

    with driver.session() as session:
        result = session.run(query, **(query_params or {}))
        columns = list(result.keys())
        rows = [record.data() for record in result]

    csv_path = output_dir / f"{query_name}.csv"
    _write_csv(csv_path, columns, rows)

    return QueryExecutionResult(
        query_name=query_name,
        csv_path=str(csv_path.as_posix()),
        row_count=len(rows),
        columns=columns,
    )


def _write_manifest(
    manifest_path: Path, results: list[QueryExecutionResult], runtime_s: float
) -> None:
    manifest_path.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# Assignment Query Execution Manifest",
        "",
        f"Generated at: {datetime.now().isoformat(timespec='seconds')}",
        f"Runtime (s): {runtime_s:.2f}",
        "",
        "| Query | CSV | Rows | Columns |",
        "| --- | --- | ---: | --- |",
    ]

    for result in results:
        columns = ", ".join(result.columns)
        lines.append(
            f"| {result.query_name} | {result.csv_path} | {result.row_count} | {columns} |"
        )

    manifest_path.write_text("\n".join(lines), encoding="utf-8")


def run_assignment_workflow(
    ifc_path: Path,
    output_dir: Path,
    clear_db: bool,
    skip_import: bool,
    query_names: list[str] | None,
    rules_path: Path,
) -> None:
    uri, username, password = load_neo4j_config()
    if not all([uri, username, password]):
        raise ValueError(
            "Missing Neo4j config in .env (NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD)"
        )

    selected_queries = query_names or ASSIGNMENT_QUERY_FILES
    rules = _load_quality_rules(rules_path)

    query_parameter_map: dict[str, dict[str, Any]] = {
        "q05_expected_property_with_empty_value": {
            "rules": rules.get("q05_expected_properties", [])
        },
        "q08_properties_outside_permitted_set": {
            "rules": rules.get("q08_permitted_values", [])
        },
    }

    start_time = time.time()

    if not skip_import:
        print("[1/3] Loading IFC and importing to Neo4j...")
        filtered_elements, ifc_file = filter_physical_elements(str(ifc_path))
        stats = save_to_neo4j(
            filtered_elements,
            ifc_file,
            uri=uri,
            username=username,
            password=password,
            clear_db=clear_db,
        )
        print(f"Import complete: {stats}")
    else:
        print("[1/3] Skipping IFC import as requested.")

    print("[2/3] Running data-quality Cypher queries and exporting CSV...")
    results: list[QueryExecutionResult] = []
    query_loader = QueryLoader(queries_dir=DEFAULT_QUERIES_DIR)
    with GraphDatabase.driver(uri, auth=(username, password)) as driver:
        driver.verify_connectivity()
        for query_name in selected_queries:
            result = _run_query(
                driver,
                query_loader,
                query_name,
                output_dir,
                query_params=query_parameter_map.get(query_name),
            )
            results.append(result)
            print(
                f"- {result.query_name}: {result.row_count} rows -> {result.csv_path}"
            )

    total_runtime = time.time() - start_time

    print("[3/3] Writing execution manifest...")
    manifest_path = output_dir / "manifest.md"
    _write_manifest(manifest_path, results, total_runtime)
    print(f"Manifest written: {manifest_path.as_posix()}")
    print(f"Workflow completed in {total_runtime:.2f}s")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run IFC -> Neo4j import and assignment quality query exports."
    )
    parser.add_argument("--ifc-path", default=str(DEFAULT_IFC_PATH))
    parser.add_argument("--output-dir", default=str(DEFAULT_RESULTS_DIR))
    parser.add_argument(
        "--rules-file",
        default=str(DEFAULT_RULES_PATH),
        help="Path to JSON file containing q05/q08 quality rules.",
    )
    parser.add_argument("--skip-import", action="store_true")
    parser.add_argument(
        "--clear-db",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Clear Neo4j before import (default: true)",
    )
    parser.add_argument(
        "--query",
        action="append",
        dest="queries",
        help="Run only specific query file stem(s). Can be passed multiple times.",
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    run_assignment_workflow(
        ifc_path=Path(args.ifc_path),
        output_dir=Path(args.output_dir),
        clear_db=args.clear_db,
        skip_import=args.skip_import,
        query_names=args.queries,
        rules_path=Path(args.rules_file),
    )


if __name__ == "__main__":
    main()
