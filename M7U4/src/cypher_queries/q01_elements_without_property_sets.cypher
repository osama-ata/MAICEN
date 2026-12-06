// Q1: Elements without any associated property sets
MATCH (e:Element)
WHERE NOT EXISTS {
  (e)-[:HAS_PROPERTY_SET]->(:PropertySet)
}
RETURN
  e.id AS element_id,
  e.guid AS guid,
  e.type AS element_type,
  e.name AS element_name
ORDER BY element_type, element_id
