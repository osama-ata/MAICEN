// Q3: Elements not assigned to any building storey
MATCH (e:Element)
WHERE NOT EXISTS {
  MATCH (st:Structure {type: 'IfcBuildingStorey'})-[:AGGREGATES*0..5]->(container:Structure)-[:CONTAINS]->(e)
}
RETURN
  e.id AS element_id,
  e.guid AS guid,
  e.type AS element_type,
  e.name AS element_name
ORDER BY element_type, element_id
