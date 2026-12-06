---
canonical: https://github.com/osama-ata/ifc-to-graph-assignment/blob/main/docs/query_explanations.md
---

# Query Explanations for Data Quality Analysis

For each assignment question, this file documents:

- Data quality issue being detected
- Nodes and relationships involved
- What the query returns
- How results should be interpreted

## Q1: Elements without property sets

Cypher file:

- src/cypher_queries/q01_elements_without_property_sets.cypher

Issue detected:

- Element nodes with no HAS_PROPERTY_SET relationship.

Nodes and relationships involved:

- Element
- PropertySet
- HAS_PROPERTY_SET

Returns:

- element_id, guid, element_type, element_name

Interpretation:

- Each row is an element missing property-set linkage.
- Latest run returned 0 rows.

## Q2: Doors without fire rating

Cypher file:

- src/cypher_queries/q02_doors_missing_fire_rating.cypher

Issue detected:

- IfcDoor elements without FireRating in direct element data and property-set data.

Nodes and relationships involved:

- Element (type IfcDoor)
- PropertySet
- HAS_PROPERTY_SET

Returns:

- element_id, guid, element_name, element_type

Interpretation:

- Returned rows indicate fire-safety metadata gaps.
- Latest run returned 0 rows.

## Q3: Elements without storey assignment

Cypher file:

- src/cypher_queries/q03_elements_without_storey_assignment.cypher

Issue detected:

- Elements that cannot be linked from IfcBuildingStorey through AGGREGATES then CONTAINS paths.

Nodes and relationships involved:

- Structure (type IfcBuildingStorey)
- Structure
- Element
- AGGREGATES
- CONTAINS

Returns:

- element_id, guid, element_type, element_name

Interpretation:

- Each row is a spatial assignment issue candidate.
- Latest run returned 35 rows.

## Q4: Spaces without defined name or number

Cypher file:

- src/cypher_queries/q04_spaces_missing_name_or_number.cypher

Issue detected:

- IfcSpace structures missing valid name or number-like identifier field.

Nodes and relationships involved:

- Structure (type IfcSpace)

Returns:

- space_id, space_name, space_number, long_name, issue

Interpretation:

- Rows indicate room identification incompleteness.
- Latest run returned 26 rows, mostly missing number.

## Q5: Expected property present but empty

Cypher file:

- src/cypher_queries/q05_expected_property_with_empty_value.cypher

Issue detected:

- For configured expected properties, the property exists but has an empty value.

Configured rules:

- IfcDoor -> FireRating
- IfcWall -> IsExternal
- IfcWindow -> IsExternal
- IfcColumn -> LoadBearing
- IfcBeam -> LoadBearing

Rule source:

- config/quality_rules.json (key: q05_expected_properties)

Nodes and relationships involved:

- Element
- PropertySet
- HAS_PROPERTY_SET

Returns:

- element_id, guid, element_type, element_name, expected_property, direct_value, pset_values

Interpretation:

- Rows are explicit empty-value quality defects.
- Latest run returned 0 rows.

## Q6: Categories with highest incomplete information

Cypher file:

- src/cypher_queries/q06_element_categories_with_most_incomplete_data.cypher

Issue detected:

- Aggregated incompleteness by element category.

Indicators used:

- Missing/placeholder name
- Missing property set
- Missing storey assignment
- Missing fire rating for doors

Nodes and relationships involved:

- Element
- Structure
- PropertySet
- AGGREGATES
- CONTAINS
- HAS_PROPERTY_SET

Returns:

- element_type, total_elements, indicator counts, total_issues, issues_per_element

Interpretation:

- Prioritization view for QA work by category.
- Latest run: IfcSpace highest relative incompleteness.

## Q7: Duplicates by identifier, name, or classification code

Cypher file:

- src/cypher_queries/q07_possible_duplicates_by_id_name_classification.cypher

Issue detected:

- Repeated guid, name, or classification-reference values among elements.

Nodes and relationships involved:

- Element

Returns:

- duplicate_on, value, occurrences, element_ids

Interpretation:

- Candidate duplicates for review; not all are necessarily errors.
- Latest run returned 27 grouped duplicate signatures.

## Q8: Properties outside permitted set

Cypher file:

- src/cypher_queries/q08_properties_outside_permitted_set.cypher

Issue detected:

- Values that violate configured allowed-value sets.

Configured rules:

- IsExternal, LoadBearing, Combustible -> TRUE/FALSE/YES/NO/1/0
- Status -> NEW/EXISTING/DEMOLISH/TEMPORARY/PLANNED

Rule source:

- config/quality_rules.json (key: q08_permitted_values)

Nodes and relationships involved:

- Element
- PropertySet
- HAS_PROPERTY_SET

Returns:

- element_id, guid, element_type, element_name, property_name, source, raw_value, allowed_values

Interpretation:

- Rows indicate standardization/compliance issues.
- Latest run returned 0 rows.
