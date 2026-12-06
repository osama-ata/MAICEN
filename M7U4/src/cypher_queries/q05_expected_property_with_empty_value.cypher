// Q5: Elements with expected property present but empty
WITH [
  {element_type: 'IfcDoor', expected_property: 'FireRating'},
  {element_type: 'IfcWall', expected_property: 'IsExternal'},
  {element_type: 'IfcWindow', expected_property: 'IsExternal'},
  {element_type: 'IfcColumn', expected_property: 'LoadBearing'},
  {element_type: 'IfcBeam', expected_property: 'LoadBearing'}
] AS rules
UNWIND rules AS rule
MATCH (e:Element {type: rule.element_type})
OPTIONAL MATCH (e)-[:HAS_PROPERTY_SET]->(ps:PropertySet)
WITH e, rule,
  coalesce(toString(e[rule.expected_property]), null) AS direct_raw,
  collect(coalesce(toString(ps[rule.expected_property]), null)) AS pset_raw_values
WITH e, rule,
  direct_raw,
  [v IN pset_raw_values WHERE v IS NOT NULL] AS present_pset_values
WHERE
  (direct_raw IS NOT NULL AND trim(direct_raw) = '')
  OR any(v IN present_pset_values WHERE trim(v) = '')
RETURN
  e.id AS element_id,
  e.guid AS guid,
  e.type AS element_type,
  e.name AS element_name,
  rule.expected_property AS expected_property,
  direct_raw AS direct_value,
  present_pset_values AS pset_values
ORDER BY element_type, expected_property, element_id