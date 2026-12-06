// Q6: Element categories with highest amount of incomplete information
MATCH (e:Element)
WITH e,
  CASE WHEN coalesce(trim(toString(e.name)), '') IN ['', 'Unnamed'] THEN 1 ELSE 0 END AS missing_name,
  CASE WHEN NOT (e)-[:HAS_PROPERTY_SET]->(:PropertySet) THEN 1 ELSE 0 END AS missing_property_set,
  CASE
    WHEN NOT EXISTS {
      MATCH (st:Structure {type: 'IfcBuildingStorey'})-[:AGGREGATES*0..5]->(:Structure)-[:CONTAINS]->(e)
    } THEN 1 ELSE 0
  END AS missing_storey,
  CASE
    WHEN e.type = 'IfcDoor' AND coalesce(trim(toString(e.FireRating)), '') = '' AND NOT EXISTS {
      MATCH (e)-[:HAS_PROPERTY_SET]->(ps:PropertySet)
      WHERE coalesce(trim(toString(ps.FireRating)), '') <> ''
    } THEN 1
    ELSE 0
  END AS missing_door_fire_rating
WITH e.type AS element_type,
     count(*) AS total_elements,
     sum(missing_name) AS missing_name_count,
     sum(missing_property_set) AS missing_property_set_count,
     sum(missing_storey) AS missing_storey_count,
     sum(missing_door_fire_rating) AS missing_door_fire_rating_count,
     sum(missing_name + missing_property_set + missing_storey + missing_door_fire_rating) AS total_issues
RETURN
  element_type,
  total_elements,
  missing_name_count,
  missing_property_set_count,
  missing_storey_count,
  missing_door_fire_rating_count,
  total_issues,
  round((toFloat(total_issues) / toFloat(total_elements)), 4) AS issues_per_element
ORDER BY total_issues DESC, issues_per_element DESC, element_type
