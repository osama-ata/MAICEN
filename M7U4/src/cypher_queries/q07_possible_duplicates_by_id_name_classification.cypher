// Q7: Elements sharing same identifier, name, or classification code
CALL () {
  MATCH (e:Element)
  WHERE coalesce(trim(toString(e.guid)), '') <> ''
  WITH e.guid AS value, collect(e.id) AS element_ids, count(*) AS occurrences
  WHERE occurrences > 1
  RETURN 'guid' AS duplicate_on, value, occurrences, element_ids

  UNION ALL

  MATCH (e:Element)
  WHERE NOT coalesce(trim(toString(e.name)), '') IN ['', 'Unnamed']
  WITH e.name AS value, collect(e.id) AS element_ids, count(*) AS occurrences
  WHERE occurrences > 1
  RETURN 'name' AS duplicate_on, value, occurrences, element_ids

  UNION ALL

    MATCH (e:Element)
    WITH e, keys(e) AS property_keys
    WITH e, [k IN ['Reference', 'reference'] WHERE k IN property_keys] AS reference_keys
    WITH e,
      reduce(val = '', key IN reference_keys |
        CASE WHEN val = '' THEN coalesce(trim(toString(e[key])), '') ELSE val END
      ) AS reference_code
  WHERE reference_code <> ''
  WITH reference_code AS value, collect(e.id) AS element_ids, count(*) AS occurrences
  WHERE occurrences > 1
  RETURN 'classification_code' AS duplicate_on, value, occurrences, element_ids
}
RETURN duplicate_on, value, occurrences, element_ids
ORDER BY duplicate_on, occurrences DESC, value
