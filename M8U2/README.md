# M8U2 | Assignment | Data Visualisation for Project Management

## Task

You are a Project Controls Manager responsible for preparing an executive project review for a construction project. Using a provided dataset containing project KPIs, progress information, risk indicators, productivity metrics, and predictive analytics outputs, students must design a Decision Intelligence Dashboard and prepare an executive reporting summary.

The objective is not only to create visualisations but also to demonstrate how data can be transformed into actionable insights that support project decision-making.

The dashboard should include visual representations of project performance and provide a clear narrative answering the following questions:

What is happening in the project? Why is it happening? What is likely to happen next? What actions should be considered? Students are encouraged to apply principles of visual storytelling, dashboard design, KPI prioritisation, and AI-assisted reporting introduced during the live sessions.

## Deliverables

- Dashboard.
- Executive Reporting Summary (2–3 pages or 5 slides maximum).

## Project Environment (from pyproject.toml)

- Package name: `m8u2`
- Version: `0.1.0`
- Python requirement: `>=3.12`

Dependencies installed via `pip install -e .`:

- `dash>=4.4.0`
- `dash-bootstrap-components>=2.0.4`
- `numpy>=2.3.1`
- `openpyxl>=3.1.5`
- `pandas>=3.0.3`
- `plotly>=6.9.0`
- `tabulate>=0.10.0`

## Rubric

- KPI selection and decision relevance - 20%
- Dashboard design and visual communication - 25%
- Interpretation of project performance and risks - 20%
- Quality of executive reporting and storytelling - 20%
- Clarity of recommendations and decision support - 10%

## Submission Contents

This submission includes the following completed artifacts:

- Dashboard application: [main.py](https://github.com/osama-ata/M8U2-Data-Visualisation/blob/main/main.py)
- Executive reporting summary: [Executive_Reporting_Summary.md](https://github.com/osama-ata/M8U2-Data-Visualisation/blob/main/Executive_Reporting_Summary.md) ([PDF](https://github.com/osama-ata/M8U2-Data-Visualisation/blob/main/deliverables/Executive_Reporting_Summary.pdf))
- Data exploration script: [explore.py](https://github.com/osama-ata/M8U2-Data-Visualisation/blob/main/explore.py)
- Data exploration output report: [dashboard_data_exploration.md](https://github.com/osama-ata/M8U2-Data-Visualisation/blob/main/dashboard_data_exploration.md) ([PDF](https://github.com/osama-ata/M8U2-Data-Visualisation/blob/main/deliverables/dashboard_data_exploration.pdf))
- Dashboard Print [dashboard_print.pdf](https://github.com/osama-ata/M8U2-Data-Visualisation/blob/main/deliverables/dashboard_print.pdf.pdf)

## How To Reproduce (Assessor Guide)

### 1. Prerequisites

- Python 3.12+
- PowerShell (for the commands below)
- Project dataset file present in root folder:
  - `PTAP_IFC_PowerBI_Dataset_Student.xlsx`

### 2. Open The Project Folder

Open this folder in VS Code or terminal:

- `M8U2`

### 3. Activate Virtual Environment

Run in PowerShell:

```powershell
.venv\Scripts\activate
```

### 4. Install Dependencies (if needed)

If dependencies are not already installed in `.venv`, run:

```powershell
pip install -e .
```

### 5. Reproduce The Data Exploration Output

Generate the exploration report used to guide dashboard and narrative design:

```powershell
python explore.py
```

Expected result:

- [dashboard_data_exploration.md](dashboard_data_exploration.md) is generated/updated with KPI summaries, risk/quality/safety statistics, and data quality checks.

### 6. Run The Dashboard

Start the dashboard app:

```powershell
python main.py
```

Open in browser:

- `http://127.0.0.1:8050/`

### 7. Validate Dashboard Functionality

Use these checks during assessment:

1. Confirm filter controls are available for Contractor and Discipline.
2. Confirm KPI cards update when filters change.
3. Confirm charts render for schedule, cost, risk, quality, safety, and weather.
4. Confirm narrative section answers:
    - What is happening?
    - Why is it happening?
    - What is likely to happen next?
    - What actions should be considered?
5. Confirm top cost overrun table updates with the selected filters.

### 8. Review Executive Reporting Deliverable

Open:

- [Executive_Reporting_Summary.md](Executive_Reporting_Summary.md)

This file contains the executive narrative, interpretation of project condition, predictive outlook, and recommended actions mapped to decision owners.

## Steps Taken To Solve The Assignment

The implementation followed this workflow:

1. Parsed all workbook tables and profiled key fields using [explore.py](explore.py).
2. Produced a structured EDA report in [dashboard_data_exploration.md](dashboard_data_exploration.md) to identify KPI candidates, risk signals, and data quality gaps.
3. Selected decision-relevant KPIs aligned to project controls practice (CPI, SPI, forecast overrun, delayed elements, high risks, quality/safety alerts).
4. Built the dashboard in [main.py](main.py) with integrated views across schedule, cost, risk, quality, safety, and weather.
5. Added executive filters (Contractor, Discipline) so users can drill down to root-cause patterns.
6. Added a dynamic narrative engine in [main.py](main.py) to convert metrics into decision-oriented statements.
7. Added an action panel that recommends targeted interventions with suggested accountable owners.
8. Prepared [Executive_Reporting_Summary.md](Executive_Reporting_Summary.md) to provide the final executive storyline and decision requests.

## Rubric Alignment Summary

1. KPI selection and decision relevance:

    - KPI strip and thresholds in [main.py](main.py).

2. Dashboard design and visual communication:

    - Multi-panel dashboard layout and chart suite in [main.py](main.py).

3. Interpretation of project performance and risks:

    - Narrative + risk/quality/safety integration in [main.py](main.py).

4. Quality of executive reporting and storytelling:

    - Structured executive document in [Executive_Reporting_Summary.md](Executive_Reporting_Summary.md).

5. Clarity of recommendations and decision support:

    - Recommended actions panel in [main.py](main.py) and action plan in [Executive_Reporting_Summary.md](Executive_Reporting_Summary.md).
