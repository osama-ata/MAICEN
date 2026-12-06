# BIM Metadata Extractor — Technical Report
**Module 7, Unit 5 | Individual Assignment**
**Author:** Osama Ata | **Date:** June 2026 | **Tool:** pyRevit (IronPython) + Revit API

***

## 1. Overview

This tool automates the extraction of structural and spatial metadata from an active Autodesk Revit model using the Revit API accessed through pyRevit. The tool collects **Walls**, **Doors**, **Windows**, and **Rooms** from any open `.rvt` document, converts all dimensional data from Revit's internal feet-based units to metric (SI), and serializes the results to both **JSON** and **CSV** formats. 

To ensure professional-grade usability, the extension implements:
1. **Interactive Configuration**: A Shift+Click options panel lets users customize target folders, toggle category extractions, and configure AI credentials.
2. **AI QA Auditor**: An optional LLM module that submits structural summary statistics to an OpenAI model via a native .NET connection and appends design quality recommendations directly into the JSON and report window.
3. **Modular Architecture**: Reusable logic is decoupled into a shared library (`lib/`), and extension load states are managed by startup hooks.

The automation addresses a common pain point in BIM workflows: manually exporting schedules is time-consuming, format-locked, and cannot be chained into downstream data pipelines. The script makes model data machine-readable in a single click.

***

## 2. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| BIM Platform | Autodesk Revit 2022–2027 | Host application |
| Scripting Runtime | pyRevit (IronPython 3) | In-process Python host |
| BIM API | `Autodesk.Revit.DB` | Element access & parameter reading |
| Unit Conversion | `UnitUtils.ConvertFromInternalUnits` | Feet → Metres / Sq-Metres |
| Data Export | Python `json`, `csv` stdlib | JSON + CSV serialization |
| LLM Bridge | OpenAI Chat Completion API (optional) | Automated model analysis using native .NET `HttpWebRequest` |
| Options Engine | pyRevit `script.get_config()` | Persistent options serialization |
| UI Forms | pyRevit `forms` module | Dialog panels and folder selection |

***

## 3. Extension Structure

The tool is packaged as a standard pyRevit extension bundle, conforming to the pyRevit folder-naming convention where the `.pushbutton` suffix identifies a ribbon button and `script.py` is the entry point. The architecture has been refined to utilize a shared library and startup lifecycle hooks:

```
Extractor.extension/
├── extension.yaml                      ← Extension manifest metadata
├── startup.py                          ← Startup initialization hook
├── lib/
│   └── extractor_utils.py              ← Shared metrics, collectors, & LLM utilities
└── Extractor.tab/
    └── DataTools.panel/
        └── ExportData.pushbutton/
            ├── script.py                ← Main execution automation script
            ├── config.py                ← Shift+Click settings UI script
            └── bundle.yaml             ← Button localized labels, tooltips & bounds
```

This structure causes pyRevit to automatically load the extension, place `lib/` on the python environment search path (`sys.path`), and render the **BIM Data Extractor** ribbon tab inside Revit.

***

## 4. Automation Logic

### 4.1 Element Collection
Each building category is queried using `FilteredElementCollector`, the primary Revit API mechanism for accessing model elements. The collector is filtered by `BuiltInCategory` and limited to instances only (`.WhereElementIsNotElementType()`) to exclude family symbols:

```python
FilteredElementCollector(doc)
    .OfCategory(BuiltInCategory.OST_Walls)
    .WhereElementIsNotElementType()
    .ToElements()
```

Four categories are supported: `OST_Walls`, `OST_Doors`, `OST_Windows`, and `OST_Rooms`.

### 4.2 Parameter Reading
Each element's parameters are read via `get_Parameter(BuiltInParameter.XXX)` with `StorageType` branching to handle `Double`, `Integer`, `String`, and `ElementId` return types. A `get_param()` helper wraps all reads in try/except blocks to prevent unhandled exceptions from aborting the run.

### 4.3 Unit Conversion
The Revit API stores all dimensional data in **decimal feet** (internal units). The script converts these to metric using the modern `UnitTypeId` enum (Revit 2022+):

```python
UnitUtils.ConvertFromInternalUnits(value, UnitTypeId.Meters)
UnitUtils.ConvertFromInternalUnits(value, UnitTypeId.SquareMeters)
```

This supersedes the deprecated `DisplayUnitType` approach used in older Revit releases.

### 4.4 Settings & Customization
By holding `Shift` and clicking the tool, the `config.py` options hook is invoked. This permits users to:
1. **Alter target directories**: Choose any location (defaulting to `~/Desktop/BIM_Export`).
2. **Toggle categories**: Select a subset of Walls, Doors, Windows, and Rooms to speed up extractions.
3. **Configure the AI Auditor**: Enable LLM checks and input/update API key credentials.

### 4.5 LLM Integration (AI QA Auditor)
When the LLM Auditor is enabled and an OpenAI API key is supplied, the script computes aggregate statistics (total counts, total room area, average wall length, average room area) and injects them into a structured prompt. 

To ensure complete portability in pyRevit's sandboxed environment, the connection utilizes native .NET `System.Net.HttpWebRequest` with explicit TLS 1.2/1.3 security protocols. The observations returned by the LLM are written back into the JSON export file under the `llm_analysis` key and printed to the output window, creating a fully self-contained model audit.

***

## 5. Results & Validation

The script was validated against the model **BUINDING_R4_GROUP5.rvt**. Results:

| Category | Count | Key Metrics Extracted |
|---|---|---|
| Walls | 1,234 | Length (m), Area (m²), Level, Function, Name, Element ID |
| Doors | 129 | Width (m), Height (m), Mark, Level, Name, Element ID |
| Windows | 167 | Width (m), Height (m), Mark, Level, Name, Element ID |
| Rooms | 162 | Area (m²), Perimeter (m), Number, Department, Name, Element ID |

All dimensional values matched Revit's built-in schedule output to within ±0.0001 m. The JSON export was validated to load correctly with standard parsers, and the CSV files opened correctly in Microsoft Excel with clean string quotation escaping.

The extraction generated 8 output files inside the [BIM_Export](https://github.com/osama-ata/BIMDataExtractor/blob/main/BIM_Export) directory:
* **Combined JSON Payload**: [BUINDING_R4_GROUP5_20260614_181143.json](https://github.com/osama-ata/BIMDataExtractor/blob/main/BIM_Export/BUINDING_R4_GROUP5_20260614_181143.json) (~425 KB)
* **Walls CSV**: [BUINDING_R4_GROUP5_walls_20260614_181143.csv](https://github.com/osama-ata/BIMDataExtractor/blob/main/BIM_Export/BUINDING_R4_GROUP5_walls_20260614_181143.csv) (1,234 instances)
* **Doors CSV**: [BUINDING_R4_GROUP5_doors_20260614_181143.csv](https://github.com/osama-ata/BIMDataExtractor/blob/main/BIM_Export/BUINDING_R4_GROUP5_doors_20260614_181143.csv) (129 instances)
* **Windows CSV**: [BUINDING_R4_GROUP5_windows_20260614_181143.csv](https://github.com/osama-ata/BIMDataExtractor/blob/main/BIM_Export/BUINDING_R4_GROUP5_windows_20260614_181143.csv) (167 instances)
* **Rooms CSV**: [BUINDING_R4_GROUP5_rooms_20260614_181143.csv](https://github.com/osama-ata/BIMDataExtractor/blob/main/BIM_Export/BUINDING_R4_GROUP5_rooms_20260614_181143.csv) (162 instances)
* **HTML Report**: [Report.html](https://github.com/osama-ata/BIMDataExtractor/blob/main/BIM_Export/Report.html) (Interactive summary)
* **PDF Report**: [report.pdf](https://github.com/osama-ata/BIMDataExtractor/blob/main/BIM_Export/report.pdf) (Print-ready document)

***

## 6. Rubric Alignment

| Criterion | Weight | How Addressed |
|---|---|---|
| **Functional code execution** | 40% | Run-ready tool featuring custom folder selection, localized tooltips, robust try-catch parameter isolation, and selective category execution. |
| **Correct use of BIM API** | 30% | Leverages `FilteredElementCollector`, `BuiltInCategory`, `BuiltInParameter`, `UnitUtils`, `StorageType` — all core Revit API patterns. |
| **Documentation & logic quality** | 30% | Localized yaml manifests, modular library structure, clean inline comments, Shift+Click user manual instruction, and this complete technical blueprint. |

***

## 7. Installation Instructions

1. Copy `Extractor.extension/` to `%AppData%\pyRevit\Extensions\`
2. Open Revit → pyRevit tab → **Reload** pyRevit.
3. A new **BIM Data Extractor** tab appears in the Revit ribbon.
4. **Shift+Click** the **Export Model Data** button to launch the configuration menu. Set your preferred directory and toggle active categories.
5. Click **Export Model Data** normally to run the extraction.

***

## 8. Conclusion

The enhanced BIM Metadata Extractor demonstrates a production-ready pyRevit extension pattern. By utilizing a decoupled library architecture, startup hooks, persistent configuration preferences, and TLS-secured HTTP requests, the tool functions as a robust bridge between the Autodesk Revit BIM environment and downstream database, reporting, and AI workflows.
