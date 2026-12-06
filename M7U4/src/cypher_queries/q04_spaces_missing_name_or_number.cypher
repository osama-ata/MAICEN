// Q4: Spaces without defined name or number
// Note: number is checked using common property keys that may be present in imported data.
MATCH (s:Structure {type: 'IfcSpace'})
WITH s,
  coalesce(trim(toString(s.name)), '') AS name_value,
  keys(s) AS property_keys
WITH s, name_value,
     [k IN ['number', 'Number', 'reference', 'Reference', 'tag', 'Tag'] WHERE k IN property_keys] AS candidate_keys
WITH s, name_value,
     reduce(val = '', key IN candidate_keys |
       CASE WHEN val = '' THEN coalesce(trim(toString(s[key])), '') ELSE val END
     ) AS number_value
WHERE name_value = '' OR name_value = 'Unnamed' OR number_value = ''
RETURN
  s.id AS space_id,
  s.name AS space_name,
  number_value AS space_number,
  s.long_name AS long_name,
  CASE
    WHEN (name_value = '' OR name_value = 'Unnamed') AND number_value = '' THEN 'Missing both name and number'
    WHEN (name_value = '' OR name_value = 'Unnamed') THEN 'Missing name'
    ELSE 'Missing number'
  END AS issue
ORDER BY space_id
