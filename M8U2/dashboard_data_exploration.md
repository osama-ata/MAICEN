# Power BI Dataset Exploration Report

This document summarizes the dataset structures, key metrics, and exploratory analysis to guide the creation of the Power BI dashboard.

## 1. High-Level Metrics Summary

| KPI                        |             Value |
|:---------------------------|------------------:|
| Total Elements             |    1393           |
| Total NCRs                 |     170           |
| Total Incidents            |      86           |
| Total Risks                |     370           |
| Mean Planned %             |       0.48715     |
| Mean Actual %              |       0.568126    |
| Mean SPI                   |       1.2781      |
| Mean CPI                   |       0.953905    |
| Total Budget Cost          |       1.33663e+07 |
| Total Actual Cost          |       8.05742e+06 |
| Total Forecast Cost        |       1.43291e+07 |
| Total Earned Value         |       7.53166e+06 |
| Total Planned Value        |       6.50226e+06 |
| Total Cost Variance        | -962804           |
| Total Schedule Delay Days  |    2154           |
| Mean Delay Days            |       1.5463      |
| Number of Delayed Elements |     504           |

## 2. Table Structures & Columns

- **README**: Rows: 3, Columns: 2
- **ProjectsTable**: Rows: 1, Columns: 6
- **ElementsTable**: Rows: 1393, Columns: 23
- **ScheduleTable**: Rows: 1393, Columns: 13
- **CostTable**: Rows: 1393, Columns: 10
- **QualityTable**: Rows: 170, Columns: 9
- **SafetyTable**: Rows: 86, Columns: 9
- **RisksTable**: Rows: 370, Columns: 10
- **WeatherTable**: Rows: 365, Columns: 5
- **CalendarTable**: Rows: 365, Columns: 7
- **DimDiscipline**: Rows: 5, Columns: 1
- **DimLevel**: Rows: 6, Columns: 1
- **DimCategory**: Rows: 4, Columns: 1
- **DimStatus**: Rows: 4, Columns: 1
- **DimContractor**: Rows: 4, Columns: 1
- **PowerBI_Model**: Rows: 9, Columns: 5

## 3. Cost & Schedule Health (EVM)

- **Total Budget Cost (BAC)**: $13,366,255.24
- **Total Actual Cost (AC)**: $8,057,418.59
- **Total Earned Value (EV)**: $7,531,658.61
- **Total Cost Variance (CV)**: $-962,804.17
- **CPI Distribution**: `<1` (757), `=1` (342), `>1` (294)
- **SPI Distribution**: `<1` (504), `=1` (390), `>1` (499)

### Cost Descriptive Stats

|       |   BudgetCost |   ActualCost |   ForecastCost |   EarnedValue |   PlannedValue |          CPI |   CostVariance |
|:------|-------------:|-------------:|---------------:|--------------:|---------------:|-------------:|---------------:|
| count |      1393    |      1393    |        1393    |       1393    |        1393    | 1393         |       1393     |
| mean  |      9595.3  |      5784.22 |       10286.5  |       5406.79 |        4667.81 |    0.953905  |       -691.173 |
| std   |      6582.88 |      6322.86 |        7113.41 |       5889    |        4980.32 |    0.0820401 |       1084.35  |
| min   |       338.3  |         0    |         323.92 |          0    |           0    |    0.8       |      -5458.99  |
| 25%   |      4031.3  |       491.8  |        4321.79 |        474.79 |        1051.11 |    0.89      |      -1197.71  |
| 50%   |      8148.14 |      3603.06 |        8610.68 |       3310.42 |        2990.07 |    0.98      |       -396.57  |
| 75%   |     14704.6  |      9307.92 |       15776.1  |       8767.87 |        6811.55 |    1         |          6.79  |
| max   |     30528    |     32119.9  |       35987    |      27858.9  |       30528    |    1.11      |       1767.49  |

## 4. Schedule Details & Delays

- **Total Delayed Elements**: 504
- **Total Delay Days**: 2154
- **Average Delay (All Elements)**: 1.55 days
- **Average Delay (Delayed Elements Only)**: 4.27 days

### Schedule Status Breakdown

| ScheduleStatus   |   count |
|:-----------------|--------:|
| In Progress      |     529 |
| Completed        |     439 |
| Not Started      |     292 |
| Delayed          |     133 |

### Forecast vs Planned Finish Analysis

- Elements Forecasted Delayed: **0**
- Elements Forecasted Ahead: **0**
- Elements On Schedule: **1393**

## 5. Risk, Quality, and Safety

- **Total Risks**: 370 (High Risk / Score > 10: **116**)
- **Total Quality NCRs**: 170
- **Total Safety Incidents**: 86

### Risk Categories

| RiskCategory   |   count |
|:---------------|--------:|
| Weather        |      69 |
| Schedule       |      65 |
| Cost           |      65 |
| Safety         |      63 |
| Supply Chain   |      59 |
| Quality        |      49 |

### Incident & NCR Severities

**Safety Severity:**

| Severity   |   count |
|:-----------|--------:|
| High       |      33 |
| Low        |      30 |
| Medium     |      23 |

**Quality Severity:**

| Severity   |   count |
|:-----------|--------:|
| Low        |      72 |
| Medium     |      57 |
| High       |      29 |
| Critical   |      12 |

## 6. Weather Impact

### Weather Distribution

| WeatherImpact   |   count |
|:----------------|--------:|
| Low             |     333 |
| Medium          |      20 |
| High            |      12 |

### Weather Stats

|       |      Date |   Rain_mm |   Temperature_C |   Wind_kmh |
|:------|----------:|----------:|----------------:|-----------:|
| count |   365     | 365       |       365       |  365       |
| mean  | 46223     |   3.00247 |        18.226   |   17.5948  |
| std   |   105.511 |   5.59615 |         7.77295 |    7.44633 |
| min   | 46041     |   0       |         0.5     |    0       |
| 25%   | 46132     |   0       |        11.8     |   12.6     |
| 50%   | 46223     |   1.5     |        17.6     |   18.1     |
| 75%   | 46314     |   3.7     |        25.4     |   22.7     |
| max   | 46405     |  44.6     |        34.5     |   43       |

## 7. Data Quality (Missing Values)

### Actual Start & Finish Nulls

|              |   Missing Count |
|:-------------|----------------:|
| ActualStart  |             318 |
| ActualFinish |             954 |

### General Missing Data Summary (Top Tables)

**ScheduleTable**:

|              |   Missing Count |
|:-------------|----------------:|
| ActualStart  |             318 |
| ActualFinish |             954 |

**QualityTable**:

|           |   Missing Count |
|:----------|----------------:|
| CloseDate |             106 |

**ElementsTable**:

|           |   Missing Count |
|:----------|----------------:|
| Length_m  |            1393 |
| Area_m2   |            1393 |
| Volume_m3 |            1393 |
