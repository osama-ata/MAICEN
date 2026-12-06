---
canonical: https://github.com/osama-ata/ifc-to-graph-assignment/blob/main/docs/screenshots_checklist.md
---

# Screenshot Checklist for Submission

## Transformation Evidence

- IFC import execution in terminal:
  - Command: .venv/Scripts/python.exe run_assignment.py
  - Include lines showing import stats and query export summary
  ![Command: python run_assignment.py, including lines showing import stats and query export summary](./screenshots/01.png)

- Neo4j graph overview:
  - Show Project, Element, Structure, PropertySet, Material nodes
  ![Neo4j graph overview](./screenshots/02.png)

- Label counts query output in Neo4j Browser:
  - MATCH (n) RETURN labels(n), count(*)
  ![Label counts query output in Neo4j Browser](./screenshots/03.png)

---

## Query Evidence

- Query q03 result table visible in Neo4j Browser
  ![Query q03 result](./screenshots/Q3.png)

- Query q04 result table visible in Neo4j Browser
  ![Query q04 result](./screenshots/Q4.png)

- Query q06 result table visible in Neo4j Browser
  ![Query q06 result](./screenshots/Q6.png)

- Query q07 result table visible in Neo4j Browser
  ![Query q07 result](./screenshots/Q7.png)

---

## Screenshots With Code Snippets

- Snippet from run_assignment.py showing configuration and imports
  ![python configuration and imports](./screenshots/code_01.svg)

- pyproject.toml file
  ![pyproject.toml file](./screenshots/code_02.svg)
