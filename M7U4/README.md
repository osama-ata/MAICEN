---
canonical: https://github.com/osama-ata/ifc-to-graph-assignment/blob/main/README.md
---


# IFC to Neo4j Assignment App

This project imports an IFC model into Neo4j, runs eight data-quality Cypher checks, exports CSV evidence, and presents results in a Streamlit UI.

## Prerequisites

- Python 3.12+
- Neo4j running locally (for example via `docker compose up -d`)
- `.env` file with:
 	- `NEO4J_URI`
 	- `NEO4J_USERNAME`
 	- `NEO4J_PASSWORD`

## Setup

Using `uv` (recommended):

```bash
uv sync
```

Using `pip`:

```bash
python -m venv .venv
.venv/Scripts/activate
pip install -e .
```

## Run

Start the Streamlit app:

```bash
streamlit run app.py
```

Run the full assignment workflow from CLI:

```bash
.venv/Scripts/python.exe run_assignment.py
```

Useful options:

```bash
.venv/Scripts/python.exe run_assignment.py --skip-import
.venv/Scripts/python.exe run_assignment.py --rules-file config/quality_rules.json
```

## Streamlit App Features

- Connection check for Neo4j credentials from `.env`
- Run assignment workflow from UI
- Show workflow logs in-app
- Render assignment report from `docs/assignment_solution.md`
- Render manifest from `docs/results/manifest.md`
- Show each Cypher query and its CSV output table

## Outputs

Generated artifacts are written under `docs/results/`:

- `q01...q08` CSV files
- `manifest.md`

## Assignment Deliverables

- `docs/assignment_solution.md`
- `docs/query_explanations.md`
- `docs/results_interpretation.md`
- `docs/screenshots_checklist.md`

## Source Reference

- <https://github.com/mugojames254/ifc-graph-database>
