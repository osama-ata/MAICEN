---
canonical: https://github.com/osama-ata/ifc-to-graph-assignment/blob/main/docs/sessions_code.md
---

# Code Used in Live Sessions

Here is all the functional programming code snippets, database queries, and terminal commands extracted from the slides, organized by the session they appear in:

## Live Session 1: IFC as a data model

### EXPRESS Schema Definition (Slide 9)

```text
ENTITY IfcWall  
  SUPERTYPE OF (ONEOF (IfcWallStandardCase))  
  SUBTYPE OF (IfcBuiltElement);  
  PredefinedType : OPTIONAL IfcWallTypeEnum;  
WHERE  
  CorrectPredefinedType : NOT(EXISTS (PredefinedType)) OR   
                          ((PredefinedType = IfcWallTypeEnum.USERDEFINED) AND EXISTS (SELF\\IfcObject.ObjectType));  
  CorrectTypeAssigned : (SIZEOF(IsTypedBy) = 0) OR   
                        ('IFC4X3_DEV_c24e347b.IFCWALLTYPE' IN TYPEOF(SELF\\IfcObject.IsTypedBy[1].RelatingType));  
END_ENTITY;
```

### Pandas/Numpy Data Processing (Slide 33)

```Python  
import pandas as pd  
import numpy as np  
from datetime import datetime  
import re

FILENAME = "B1.M2.T2-datos_con_consumos.csv"  
df = pd.read_csv(FILENAME)  
print("Archivo cargado:", FILENAME)

df["elemento"] = df["elemento"].astype(str).str.strip().str.title()

df["cantidad"] = pd.to_numeric(df["cantidad"], errors="coerce").fillna(0)  
df["horas_empleadas"] = pd.to_numeric(df["horas_empleadas"], errors="coerce").fillna(0)  
df["coste_unitario"] = pd.to_numeric(df["coste_unitario"], errors="coerce").fillna(0)

for c in df.columns:  
    if "consumo" in c.lower():  
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)

col_hormigon = None  
col_acero = None  
for c in df.columns:  
    cl = c.lower()  
    if "consumo" in cl and ("horm" in cl or "concreto" in cl):  
        col_hormigon = c  
    if "consumo" in cl and "acero" in cl:  
        col_acero = c

df["Rendimiento_h"] = np.where(df["horas_empleadas"] > 0, df["cantidad"] / df["horas_empleadas"], 0)

df["Indice_Hormigon"] = 0  
if col_hormigon:  
    df["Indice_Hormigon"] = np.where(  
        (df[col_hormigon] != 0) & (df["cantidad"] != 0),  
        df[col_hormigon] / df["cantidad"],  
        0  
    )
```

## Live Session 2: From IFC to Dataset

### Environment Setup & Library Ingestion (Slides 10, 11, 12, 15)

```Bash  
!pip install ifcopenshell pandas
```

```Python  
import ifcopenshell

model = ifcopenshell.open('Duplex_A_20110907_optimized.ifc')  
model.schema_identifier

# Intelligent filtering  
walls = model.by_type('IfcWall')  
elements = model.by_type('IfcElement')

# Unit normalization scale factor retrieval  
import ifcopenshell.util.unit  
scale = ifcopenshell.util.unit.calculate_unit_scale(model)
```

### Relational Navigation & Extraction Automation (Slides 17, 19, 20, 22)

```Python  
# Property extraction  
from ifcopenshell.util.element import get_psets  
data = get_psets(element_by_id)

# Hierarchical container localization  
from ifcopenshell.util.element import get_container  
container = get_container(element_by_id)

# Reverse decomposition navigation  
from ifcopenshell.util.element import get_decomposition  
decomposition = get_decomposition(container)

# Material layers collection iteration  
import ifcopenshell.util.element  
wall = model.by_type("IfcWall")[0]  
material = ifcopenshell.util.element.get_material(wall)

for layer in material.ForLayerSet.MaterialLayers:  
    print(layer.Material.Name)
```

### Tabular Transformation & Class Architecture (Slides 25, 31, 33)

```Python  
import pandas as pd  
df = pd.DataFrame(data_list)

# Modular architecture class skeleton  
class IFCExtractor:  
    def __init__(self, ifc_paths):  
        if isinstance(ifc_paths, (str, Path)):  
            ifc_paths = [ifc_paths]  
        self.ifc_paths = [Path(p) for p in ifc_paths]  
        self.models = []

# Extraction structural audit query  
orphans = walls_df[walls_df["container_class"].isnull()]  
print(orphans[["global_id"]])
```

### Streamlit Dashboard UI initialization (Slide 34)

```Python  
# writefile app.py  
# app.py  
import streamlit as st  
import pandas as pd
```

## Live Session 3: Structuring and Validating Data

### Rule Targeting & Quality Evaluation Scripts (Slides 21, 22, 23, 24, 25, 26)

```Python  
# Target scope definition  
walls = model.by_type("IfcWall")

# Extract properties for rule engine evaluation  
ifcopenshell.util.element.get_psets(element)

# Property existence verification rule
if "FireRating" not in psets:  
    issue("Missing FireRating")

# GUID Uniqueness rule matrix validation  
df[df.duplicated("GlobalId", keep=False)]

# Numeric boundary evaluation rule  
if thickness <= 0:  
    issue("Invalid thickness")

# Spatial relationship containment rule  
container = ifcopenshell.util.element.get_container(element)
```

## Live Session 4: From Data to Insight

### Cypher Graph Pattern Matching & Evaluation Queries (Slides 14, 15)

```Cypher  
// Spatial element allocation count query  
MATCH (s:Storey)-[:CONTAINS]->(e:Element)  
WHERE Type="Wall"  
RETURN s.Name, count(e)

// Missing parameter/compliance quality check query  
MATCH (w:IfcWall)  
WHERE NOT EXISTS(w.FireRating)  
RETURN w.GlobalId  
```
