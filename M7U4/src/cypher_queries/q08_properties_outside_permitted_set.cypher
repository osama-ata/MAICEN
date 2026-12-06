// Q8: Properties with values outside a permitted set
// Parameter: $rules = [{property, allowed:[...]}, ...]
WITH coalesce($rules, [
  {property: 'IsExternal', allowed: ['TRUE', 'FALSE', 'YES', 'NO', '1', '0']},
  {property: 'LoadBearing', allowed: ['TRUE', 'FALSE', 'YES', 'NO', '1', '0']},
  {property: 'Combustible', allowed: ['TRUE', 'FALSE', 'YES', 'NO', '1', '0']},
  {property: 'Status', allowed: ['NEW', 'EXISTING', 'DEMOLISH', 'TEMPORARY', 'PLANNED']}
]) AS rules
UNWIND rules AS rule
MATCH (e:Element)
OPTIONAL MATCH (e)-[:HAS_PROPERTY_SET]->(ps:PropertySet)
WITH e, rule,
  coalesce(toString(e[rule.property]), null) AS direct_value,
  [v IN collect(coalesce(toString(ps[rule.property]), null)) WHERE v IS NOT NULL] AS pset_values
UNWIND (
  CASE WHEN direct_value IS NULL THEN [] ELSE [{source: 'Element', raw_value: direct_value}] END
  + [v IN pset_values | {source: 'PropertySet', raw_value: v}]
) AS observed
WITH e, rule.property AS property_name, rule.allowed AS allowed,
     observed.source AS source,
     trim(toUpper(observed.raw_value)) AS normalized_value,
     observed.raw_value AS raw_value
WHERE normalized_value <> '' AND NOT normalized_value IN allowed
RETURN
  e.id AS element_id,
  e.guid AS guid,
  e.type AS element_type,
  e.name AS element_name,
  property_name,
  source,
  raw_value,
  allowed AS allowed_values
ORDER BY property_name, element_type, element_id
