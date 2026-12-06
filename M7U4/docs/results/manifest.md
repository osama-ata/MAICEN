---
canonical: https://github.com/osama-ata/ifc-to-graph-assignment/blob/main/docs/results/manifest.md
---

# Assignment Query Execution Manifest

Generated at: 2026-06-14T13:30:01
Runtime (s): 0.09

| Query | CSV | Rows | Columns |
| --- | --- | ---: | --- |
| q01_elements_without_property_sets | C:/Users/osama/coding/M7U4/docs/results/q01_elements_without_property_sets.csv | 0 | element_id, guid, element_type, element_name |
| q02_doors_missing_fire_rating | C:/Users/osama/coding/M7U4/docs/results/q02_doors_missing_fire_rating.csv | 0 | element_id, guid, element_name, element_type |
| q03_elements_without_storey_assignment | C:/Users/osama/coding/M7U4/docs/results/q03_elements_without_storey_assignment.csv | 35 | element_id, guid, element_type, element_name |
| q04_spaces_missing_name_or_number | C:/Users/osama/coding/M7U4/docs/results/q04_spaces_missing_name_or_number.csv | 26 | space_id, space_name, space_number, long_name, issue |
| q05_expected_property_with_empty_value | C:/Users/osama/coding/M7U4/docs/results/q05_expected_property_with_empty_value.csv | 0 | element_id, guid, element_type, element_name, expected_property, direct_value, pset_values |
| q06_element_categories_with_most_incomplete_data | C:/Users/osama/coding/M7U4/docs/results/q06_element_categories_with_most_incomplete_data.csv | 7 | element_type, total_elements, missing_name_count, missing_property_set_count, missing_storey_count, missing_door_fire_rating_count, total_issues, issues_per_element |
| q07_possible_duplicates_by_id_name_classification | C:/Users/osama/coding/M7U4/docs/results/q07_possible_duplicates_by_id_name_classification.csv | 27 | duplicate_on, value, occurrences, element_ids |
| q08_properties_outside_permitted_set | C:/Users/osama/coding/M7U4/docs/results/q08_properties_outside_permitted_set.csv | 0 | element_id, guid, element_type, element_name, property_name, source, raw_value, allowed_values |
