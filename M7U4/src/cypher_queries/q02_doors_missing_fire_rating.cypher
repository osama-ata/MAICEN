// Q2: Doors without a defined FireRating (direct property or via property set)
MATCH (e:Element)
WHERE e.type = 'IfcDoor'
WITH e,
  coalesce(trim(toString(e.FireRating)), '') AS direct_fire_rating
OPTIONAL MATCH (e)-[:HAS_PROPERTY_SET]->(ps:PropertySet)
WITH e, direct_fire_rating,
     [p IN collect(coalesce(trim(toString(ps.FireRating)), '')) WHERE p <> ''] AS pset_fire_ratings
WHERE direct_fire_rating = '' AND size(pset_fire_ratings) = 0
RETURN
  e.id AS element_id,
  e.guid AS guid,
  e.name AS element_name,
  e.type AS element_type
ORDER BY element_id
