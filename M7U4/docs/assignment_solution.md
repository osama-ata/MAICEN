---
canonical: https://github.com/osama-ata/ifc-to-graph-assignment/blob/main/docs/assignment_solution.md
---

# IFC to Graph Assignment Solution

## 1. Objective

This repository transforms an IFC model into a Neo4j graph and runs the required data-quality checks.

Model file used:

- models/Sample_IFC4.3_ARCH.ifc

## 2. Implementation Summary

The codebase was extended with:

- End-to-end runner: run_assignment.py
- Eight assignment Cypher queries in src/cypher_queries
- Configurable quality rules: config/quality_rules.json
- Automated CSV export to docs/results
- Execution manifest: docs/results/manifest.md

## 3. IFC to Graph Transformation Process

### Step 1: Load IFC and extract entities

Code path:

- src/element_filter.py

Main extraction functions:

- filter_physical_elements
- extract_element_properties
- extract_spatial_info
- extract_property_sets
- extract_material_info
- extract_spatial_hierarchy
- extract_all_structures

Extracted data includes:

- Element metadata (id, guid, type, name)
- Key properties (for example FireRating, IsExternal, LoadBearing, Status)
- Quantity properties (area, length, volume by IFC type)
- Spatial containment and hierarchy
- Property set records
- Material associations

### Step 2: Build graph in Neo4j

Code path:

- src/neo4j_store.py

Cypher templates used for graph creation:

- create_project.cypher
- create_elements_batch.cypher
- create_structures_batch.cypher
- create_aggregates_batch.cypher
- create_structure_contains.cypher
- create_project_contains.cypher
- create_property_sets_batch.cypher
- create_materials_batch.cypher
- create_metadata.cypher

### Step 3: Run quality analysis queries and export results

Code path:

- run_assignment.py
- src/query_loader.py
- src/cypher_queries/q01...q08

Exported evidence:

- docs/results/q01_elements_without_property_sets.csv
- docs/results/q02_doors_missing_fire_rating.csv
- docs/results/q03_elements_without_storey_assignment.csv
- docs/results/q04_spaces_missing_name_or_number.csv
- docs/results/q05_expected_property_with_empty_value.csv
- docs/results/q06_element_categories_with_most_incomplete_data.csv
- docs/results/q07_possible_duplicates_by_id_name_classification.csv
- docs/results/q08_properties_outside_permitted_set.csv
- docs/results/manifest.md

## 4. Graph Model Definition

### Node labels

- Project
- Element
- Structure
- PropertySet
- Material

### Relationships

- Project-[:CONTAINS]->Element
- Structure-[:CONTAINS]->Element
- Structure-[:AGGREGATES]->Structure
- Element-[:HAS_PROPERTY_SET]->PropertySet
- Element-[:HAS_MATERIAL]->Material

### Key properties used in quality checks

Element:

- id
- guid
- name
- type
- FireRating
- IsExternal
- LoadBearing
- Status
- Reference (when present)

Structure:

- id
- name
- type
- long_name
- elevation

PropertySet:

- id
- name
- dynamic IFC properties

## 5. Assignment Query Coverage

All required questions are implemented under src/cypher_queries:

- q01_elements_without_property_sets.cypher
- q02_doors_missing_fire_rating.cypher
- q03_elements_without_storey_assignment.cypher
- q04_spaces_missing_name_or_number.cypher
- q05_expected_property_with_empty_value.cypher
- q06_element_categories_with_most_incomplete_data.cypher
- q07_possible_duplicates_by_id_name_classification.cypher
- q08_properties_outside_permitted_set.cypher

Detailed explanation is in docs/query_explanations.md.

## 6. Execution Procedure

1. Ensure Neo4j is up: docker compose up -d.
2. Ensure .env contains NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD.
3. Run:

   .venv/Scripts/python.exe run_assignment.py

   Optional custom rules file:

   .venv/Scripts/python.exe run_assignment.py --rules-file config/quality_rules.json

This performs:

- Graph import (clear_db is true by default)
- Execution of all eight quality queries
- Applies q05 and q08 rules from config/quality_rules.json
- CSV export to docs/results
- Manifest generation

## 7. Result Snapshot (latest run)

From docs/results/manifest.md:

- q01: 0 rows
- q02: 0 rows
- q03: 35 rows
- q04: 26 rows
- q05: 0 rows
- q06: 7 rows
- q07: 27 rows
- q08: 0 rows

Interpretation summary:

- Property-set completeness is strong for imported Element nodes (q01=0).
- No doors were found without FireRating (q02=0).
- Missing storey assignment exists (q03).
- Spaces frequently have no explicit number field captured (q04).
- Duplicate values exist and need semantic review (q07).

Detailed interpretation is in docs/results_interpretation.md.

## 8. Screenshot Evidence Checklist

Capture these for final submission:

- Neo4j graph overview after import
- Label count query output
- Example result tables for q03 and q04
- docs/results folder showing CSV files
- docs/results/manifest.md opened in editor

Detailed checklist is in docs/screenshots_checklist.md.

## 9. Rubric Mapping

- Graph model coherence: Section 4
- IFC to graph transformation process: Section 3
- Query quality and correctness: Section 5 + docs/query_explanations.md
- Interpretation of results: Section 7 + docs/results_interpretation.md
- Documentation clarity and evidence: this file + docs/screenshots_checklist.md + docs/results
