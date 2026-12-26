# Master's in AI for Architecture and Construction (MAICEN-1125)

![Institution](https://img.shields.io/badge/Institution-Zigurat%20Institute%20of%20Technology-blue)
![Course](https://img.shields.io/badge/Course-MAICEN--1125-green)

This repository contains the assignments for the **Master's in AI for Architecture and Construction** program at the **Zigurat Institute of Technology**. Each module's project is organized into its own directory, containing all relevant code, documentation, and resources.

## Repository Structure

The repository is organized by course modules. Each module's folder contains the assignment(s) for that unit.

```
.
├── M2U1/   FIDIC Notice Generator
├── M2U2/   Project Data Handling with Python
├── M2U3/   RAG Mini Project (n8n)
├── M3U3/   PPE compliance detection (YOLO)
├── M4U1/   Predictive Engine for Building Energy Efficiency
├── M4U2/   NLP for Construction Document Analysis
├── M5U2/   n8n RAG workflow
├── M5U3/   BIM Guard ethical assessment
├── M7U2/   Dynamo / Revit assignment
├── M7U3/   Plannerly: AI-generated contract, model checking and QA dashboard
├── M7U4/   IFC to Neo4j data-quality checks
├── M7U5/   BIM Metadata Extractor (pyRevit)
├── M8U2/   Data Visualisation for Project Management
├── M8U3/   Full-screen 3D model viewer (GLB and Gaussian splats)
├── M8U4/   Vector Clause
├── M9U1/   Parametric urbanism: Al Mubarraz
├── M9U2/   Individual assignment
├── M9U3/   Shuqaiq 4 digital twin roadmap
├── projects/  Related projects
└── README.md
```

## Assignments Overview

| Module          | Assignment Title                                 | Description                                                                                                                                                     |
| :-------------- | :----------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [M2U1](./M2U1/) | FIDIC Notice Generator                           | A tool to automate the generation of FIDIC notices based on contract conditions.                                                                                |
| [M2U2](./M2U2/) | Project Data Handling with Python                | A Python script for analyzing project cost data, highlighting overruns and delays.                                                                              |
| [M2U3](./M2U3/) | RAG Mini Project (n8n)                           | A simple RAG-style workflow that loads project data, filters relevant subsets, and answers using only retrieved context.                                        |
| [M3U3](./M3U3/) | PPE Compliance Detection (YOLO)                  | Computer-vision pipeline that detects workers with and without personal protective equipment, refactored from a notebook into a modular Python package.         |
| [M4U1](./M4U1/) | Predictive Engine for Building Energy Efficiency | Supervised ML pipeline (Linear Regression vs Random Forest) to predict Heating Load from building geometry. Random Forest achieved R² = 0.9977.                 |
| [M4U2](./M4U2/) | NLP for Construction Document Analysis           | Rule-based NLP pipeline to extract structured data from an unstructured construction contract, with summarisation, prompt engineering, and critical commentary. |
| [M5U2](./M5U2/) | n8n RAG Workflow                                 | Base retrieval-augmented-generation workflow built in n8n (importable JSON; API keys redacted).                                                                   |
| [M5U3](./M5U3/) | BIM Guard Ethical Assessment                     | Ethical assessment of the BIM Guard concept.                                                                                                                   |
| [M7U2](./M7U2/) | Dynamo / Revit Assignment                        | Dynamo graph, exported data, screenshots and report (Group 5 assignment, individual outputs).                                                                   |
| [M7U3](./M7U3/) | Plannerly AI Workflow and QA Dashboard           | AI-assisted project contract and model-checking ruleset in Plannerly, with a script-built dashboard combining check results and quantity/cost alignment.        |
| [M7U4](./M7U4/) | IFC to Neo4j Data-Quality Checks                 | Imports an IFC model into Neo4j, runs eight Cypher data-quality checks, exports CSV evidence and presents results in a Streamlit app.                          |
| [M7U5](./M7U5/) | BIM Metadata Extractor                           | pyRevit tool that extracts structural and spatial metadata from a Revit model through the Revit API, with a technical report.                                   |
| [M8U2](./M8U2/) | Data Visualisation for Project Management        | Executive project-review dashboard and reporting summary built from an IFC-derived project dataset.                                                             |
| [M8U3](./M8U3/) | Full-Screen 3D Model Viewer                      | Lightweight viewer for GLB models and Gaussian splats. Source only here; models are not included. Live preview: <https://maicen.github.io/m8-u3-3d-viewer/>     |
| [M8U4](./M8U4/) | Vector Clause                                    | Individual report on the Vector Clause concept.                                                                                                                 |
| [M9U1](./M9U1/) | Parametric Urbanism: Al Mubarraz                 | Report, slides, Grasshopper definition and screenshots for a parametric urbanism study.                                                                         |
| [M9U2](./M9U2/) | Individual Assignment                            | Report and slides.                                                                                                                                              |
| [M9U3](./M9U3/) | Shuqaiq 4 Digital Twin Roadmap                   | Digital twin roadmap report for Shuqaiq 4.                                                                                                                      |

## Group Work

Group assignments are credited to the whole team and are not republished here.

- **M4U3**: PPE Compliance Detection System, Group 5. See <https://github.com/osama-ata/M4U3>.
- **M6U1-U2**: Parametric Building Design with Grasshopper and Rhino.Inside Revit, Group 5.
- **M6U3**: BIM workflow automation analysis and redesign, group assignment.
- **M3U1-U2**, **M5U1**, **M7U1**, **M8U1**: Group 5 assignments.
- **M9U4**: Porte de la Chapelle client briefing, Group 5.
- **M10**: Final Master's Project, Group 5: BIM Guard. See <https://github.com/maicen/bim-guard>.

## Projects

- [BIM Guard](https://github.com/maicen/bim-guard) and [BIM Guard evaluation](https://github.com/maicen/bim-guard-evaluation): the Group 5 Final Master's Project (M10).
- [`projects/arcgis-south-new-brighton`](./projects/arcgis-south-new-brighton/): ArcGIS Online diagnosis map for South New Brighton / Southshore, Christchurch.

## Running the Code

Ensure UV is installed in your Python environment:

```bash
pip install uv
```

Install dependencies for each module by navigating to the respective directory and running:

```bash
uv install
```

### M2U1: FIDIC Notice Generator

### M2U2: Project Data Handling with Python

```bash
streamlit run M2U2/main.py
```

### M2U3: RAG Mini Project (n8n)

### M4U1: Predictive Engine

```bash
jupyter notebook M4U1/M4U1_Predictive_Engine.ipynb
```

### M4U2: NLP Pipeline

```bash
python3 M4U2/m4_u2_nlp_assignment_02.py
```

## How to Cite

If you reference this repository or any module in your MAICEN coursework or research, please cite it as:

```bibtex
@software{ata_maicen_1125,
  author       = {Ata, Osama},
  title        = {Master's in AI for Architecture and Construction (MAICEN-1125)},
  year         = {2025},
  publisher    = {GitHub},
  url          = {https://github.com/osama-ata/MAICEN},
  note         = {ORCID: https://orcid.org/0009-0006-2951-5712}
}
```

Citation metadata is also provided in [`CITATION.cff`](./CITATION.cff).

## About the Author

This repository is maintained by **Osama Ata** ([ORCID](https://orcid.org/0009-0006-2951-5712)).

- GitHub: [osama-ata](https://github.com/osama-ata)
- LinkedIn: [Connect on LinkedIn](https://www.linkedin.com/in/osama-ata/)

---

_This repository is for educational purposes as part of the MAICEN-1125 program._
