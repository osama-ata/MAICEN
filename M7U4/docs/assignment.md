---
canonical: https://github.com/osama-ata/ifc-to-graph-assignment/blob/main/docs/assignment.md
---

# Assignment Description

Students will transform an IFC model into a structured data representation and use it to analyse the quality of the information contained in the model.

The activity consists of two parts:

## IFC to graph transformation

- Analyse the IFC structure
- Define a graph model (nodes and relationships) that includes, at a minimum:
- Nodes representing IFC elements
- Nodes representing the spatial structure of the modelNodes or properties representing property sets and values
- Relationships connecting elements to their spatial location
- Relationships connecting elements to their properties
- Convert the IFC model into a graph using Neo4j (or similar technology)

## Data quality analysis

Formulate and execute queries to analyse the data

## Students must develop one or more Cypher queries that answer the following questions

- Which elements in the model do not have any associated property sets?
- Which doors do not have a fire rating property defined?
- Which elements are not assigned to any storey?
- Which spaces do not have a defined name or number?
- Which elements have an expected property but with an empty value?
- Which categories of elements contain the highest amount of incomplete information?
- Are there elements with the same identifier, name or classification code?
- Which elements have properties with values outside a permitted set?

## Each query must be accompanied by a brief explanation including

- What data quality issue is being detected
- Which nodes and relationships are involved
- What the query returns
- How the results should be interpreted

The focus of the exercise is not only on technical implementation, but on the ability to use structured data to answer meaningful questions about the model.

## Deliverables

- Description of the process used to transform the IFC into a graph, including screenshots
- Cypher query(ies) developed
- Query results exported as CSV

## Minimum requirements for evaluation

To be evaluated, the submission must include at least:

- A clear explanation of the transformation process
- An explicitly defined graph model
- At least one functional Cypher query
- At least one result exported as CSV
- An interpretation of the obtained results

## Rubric

| Criterion | Weight | Description |
| --- | --- | --- |
| Definition and coherence of the graph model | 25% | The graph model should be well structured, consistent with the IFC schema and suitable for analysing relevant information. Nodes, relationships and properties must be clearly defined and justified. |
| IFC to graph transformation process | 20% | Clarity, correctness and traceability of the conversion process will be assessed. The submission must show how the IFC file is transformed into a Neo4j graph, including tools, transformation criteria and evidence of correct data loading. |
| Quality and correctness of Cypher queries | 25% | Queries must be functional, well-structured and able to answer relevant data quality questions. Proper use of nodes, relationships, filters, aggregations and conditions will be evaluated. |
| Interpretation of results and identified data issues | 15% | Ability to interpret results and extract meaningful conclusions about model quality. Results must be explained, including detected issues and their potential impact. |
| Clarity of documentation and supporting evidence | 15% | Organization, clarity of explanations, quality of screenshots, correct identification of submitted files and overall coherence of the presentation will be assessed. |
