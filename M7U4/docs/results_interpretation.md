---
canonical: https://github.com/osama-ata/ifc-to-graph-assignment/blob/main/docs/results_interpretation.md
---

# Results Interpretation

Source files:

- docs/results/manifest.md
- docs/results/q01_elements_without_property_sets.csv
- docs/results/q02_doors_missing_fire_rating.csv
- docs/results/q03_elements_without_storey_assignment.csv
- docs/results/q04_spaces_missing_name_or_number.csv
- docs/results/q05_expected_property_with_empty_value.csv
- docs/results/q06_element_categories_with_most_incomplete_data.csv
- docs/results/q07_possible_duplicates_by_id_name_classification.csv
- docs/results/q08_properties_outside_permitted_set.csv

## Executive Summary

The model import and quality query suite executed successfully. The strongest data-quality concerns in this run are:

1. Spatial assignment completeness (q03)
2. Space identification completeness (q04)
3. Duplicate value patterns requiring semantic review (q07)

No violations were found for:

- Missing property sets on elements (q01)
- Missing door fire rating (q02)
- Expected but empty targeted values (q05)
- Values outside permitted sets for configured rules (q08)

## Query-by-Query Interpretation

### Q1: Elements without property sets

- Rows: 0
- Interpretation: All imported Element nodes are connected to at least one PropertySet.

### Q2: Doors without fire rating

- Rows: 0
- Interpretation: Fire rating is present for doors either directly or via property set.

### Q3: Elements without storey assignment

- Rows: 35
- Interpretation: There are elements not reachable from IfcBuildingStorey through AGGREGATES and CONTAINS paths. These should be reviewed for spatial placement consistency.

### Q4: Spaces missing name or number

- Rows: 26
- Interpretation: Many IfcSpace nodes are missing number-like identifiers even when names exist. This impacts room-level indexing and downstream scheduling workflows.

### Q5: Expected property present but empty

- Rows: 0
- Interpretation: For configured expected properties (FireRating, IsExternal, LoadBearing), no explicit empty string values were found.

### Q6: Categories with highest incomplete information

- Rows: 7 aggregated categories
- Interpretation highlights:
  - IfcSpace: total_elements=26, total_issues=26, issues_per_element=1.0
  - IfcSlab: total_elements=25, total_issues=9, issues_per_element=0.36
  - Other categories in this run show low or zero incompleteness under current rules.

### Q7: Duplicates by id/name/classification

- Rows: 27 grouped duplicate signatures
- Interpretation:
  - Most duplicates are in classification_code and name values.
  - These may represent repeated type definitions and should be checked case-by-case before classifying as errors.

### Q8: Values outside permitted sets

- Rows: 0
- Interpretation: No nonconforming values detected for configured allowed sets.

## Recommended Follow-up Actions

1. Resolve missing storey assignment for rows in q03 CSV.
2. Define and populate a canonical space number property for room entities.
3. Review duplicate clusters in q07 and classify each as expected reuse versus modeling issue.
4. Extend permitted-value rules and expected-property mappings if project standards require stricter QA.

Rule configuration file:

- config/quality_rules.json
