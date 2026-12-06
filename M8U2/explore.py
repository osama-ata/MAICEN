import pandas as pd
import os


def main():
    file_path = "PTAP_IFC_PowerBI_Dataset_Student.xlsx"
    output_md = "dashboard_data_exploration.md"

    print(f"Loading data from {file_path}...")
    try:
        xls = pd.ExcelFile(file_path)
        sheet_names = xls.sheet_names
        sheet_dfs = {sheet: xls.parse(sheet) for sheet in sheet_names}
    except FileNotFoundError:
        print(f"Error: Could not find the file at {file_path}.")
        return

    # 1. Extract Sheet Shapes and Columns
    summary = {
        sheet: {"shape": df.shape, "columns": df.columns.tolist()}
        for sheet, df in sheet_dfs.items()
    }

    # Extract specific dataframes for easier access
    schedule = sheet_dfs.get("ScheduleTable", pd.DataFrame())
    cost = sheet_dfs.get("CostTable", pd.DataFrame())
    quality = sheet_dfs.get("QualityTable", pd.DataFrame())
    safety = sheet_dfs.get("SafetyTable", pd.DataFrame())
    risks = sheet_dfs.get("RisksTable", pd.DataFrame())
    weather = sheet_dfs.get("WeatherTable", pd.DataFrame())
    elements = sheet_dfs.get("ElementsTable", pd.DataFrame())

    # 2. Descriptive Stats
    schedule_stats = schedule[["Planned_%", "Actual_%", "SPI", "DelayDays"]].describe(
        include="all"
    )
    cost_stats = cost[
        [
            "BudgetCost",
            "ActualCost",
            "ForecastCost",
            "EarnedValue",
            "PlannedValue",
            "CPI",
            "CostVariance",
        ]
    ].describe()
    risk_stats = risks[["Probability", "Impact", "Score"]].describe()
    weather_stats = weather.describe()

    # 3. Status Counts & Severities
    schedule_status_counts = (
        schedule["ScheduleStatus"].value_counts()
        if "ScheduleStatus" in schedule
        else pd.Series()
    )
    cost_status_counts = (
        cost["CostStatus"].value_counts() if "CostStatus" in cost else pd.Series()
    )
    risk_status_counts = (
        risks["Status"].value_counts() if "Status" in risks else pd.Series()
    )
    quality_status_counts = (
        quality["Status"].value_counts() if "Status" in quality else pd.Series()
    )
    quality_severity = (
        quality["Severity"].value_counts() if "Severity" in quality else pd.Series()
    )
    safety_severity = (
        safety["Severity"].value_counts()
        if "Severity" in safety.columns
        else pd.Series()
    )
    risk_category_counts = (
        risks["RiskCategory"].value_counts() if "RiskCategory" in risks else pd.Series()
    )
    weather_counts = (
        weather["WeatherImpact"].value_counts()
        if "WeatherImpact" in weather
        else pd.Series()
    )

    # 4. Record Counts
    num_elements = elements.shape[0]
    num_quality = quality.shape[0]
    num_safety = safety.shape[0]
    num_risks = risks.shape[0]

    # 5. EVM & Schedule Totals
    sum_BC = cost["BudgetCost"].sum() if "BudgetCost" in cost else 0
    sum_AC = cost["ActualCost"].sum() if "ActualCost" in cost else 0
    sum_FC = cost["ForecastCost"].sum() if "ForecastCost" in cost else 0
    sum_EV = cost["EarnedValue"].sum() if "EarnedValue" in cost else 0
    sum_PV = cost["PlannedValue"].sum() if "PlannedValue" in cost else 0
    sum_CV = cost["CostVariance"].sum() if "CostVariance" in cost else 0
    sum_delay_days = schedule["DelayDays"].sum() if "DelayDays" in schedule else 0
    avg_delay = schedule["DelayDays"].mean() if "DelayDays" in schedule else 0
    num_delayed = (
        schedule[schedule["DelayDays"] > 0].shape[0] if "DelayDays" in schedule else 0
    )
    avg_delay_delayed = (
        schedule.loc[schedule["DelayDays"] > 0, "DelayDays"].mean()
        if "DelayDays" in schedule
        else 0
    )

    # 6. Date Calculations
    schedule_dates = schedule.copy()
    if "PlannedFinish" in schedule_dates and "ForecastFinish" in schedule_dates:
        for col in ["PlannedFinish", "ForecastFinish"]:
            schedule_dates[col] = pd.to_datetime(schedule_dates[col], errors="coerce")
        schedule_dates["ForecastDelay"] = (
            schedule_dates["ForecastFinish"] - schedule_dates["PlannedFinish"]
        ).dt.days
        fc_planned_diff_stats = schedule_dates["ForecastDelay"].describe()
        num_fc_delayed = schedule_dates[schedule_dates["ForecastDelay"] > 0].shape[0]
        num_fc_ahead = schedule_dates[schedule_dates["ForecastDelay"] < 0].shape[0]
        num_fc_same = schedule_dates[schedule_dates["ForecastDelay"] == 0].shape[0]
    else:
        fc_planned_diff_stats = pd.Series()
        num_fc_delayed = num_fc_ahead = num_fc_same = 0

    # 7. Distribution Metrics
    cpi_counts = {
        "<1": cost[cost["CPI"] < 1].shape[0] if "CPI" in cost else 0,
        "=1": cost[cost["CPI"] == 1].shape[0] if "CPI" in cost else 0,
        ">1": cost[cost["CPI"] > 1].shape[0] if "CPI" in cost else 0,
    }
    spi_counts = {
        "<1": schedule[schedule["SPI"] < 1].shape[0] if "SPI" in schedule else 0,
        "=1": schedule[schedule["SPI"] == 1].shape[0] if "SPI" in schedule else 0,
        ">1": schedule[schedule["SPI"] > 1].shape[0] if "SPI" in schedule else 0,
    }

    # 8. High Risk Threshold
    high_risk_count = risks[risks["Score"] > 10].shape[0] if "Score" in risks else 0

    # 9. Missing Values
    missing_summary = {sheet: df.isnull().sum() for sheet, df in sheet_dfs.items()}
    actual_dates_nulls = (
        schedule[["ActualStart", "ActualFinish"]].isnull().sum()
        if "ActualStart" in schedule
        else pd.Series()
    )

    # 10. KPI Summary DataFrame
    metrics_summary = pd.DataFrame(
        {
            "KPI": [
                "Total Elements",
                "Total NCRs",
                "Total Incidents",
                "Total Risks",
                "Mean Planned %",
                "Mean Actual %",
                "Mean SPI",
                "Mean CPI",
                "Total Budget Cost",
                "Total Actual Cost",
                "Total Forecast Cost",
                "Total Earned Value",
                "Total Planned Value",
                "Total Cost Variance",
                "Total Schedule Delay Days",
                "Mean Delay Days",
                "Number of Delayed Elements",
            ],
            "Value": [
                num_elements,
                num_quality,
                num_safety,
                num_risks,
                schedule_stats.loc["mean", "Planned_%"]
                if "mean" in schedule_stats.index
                else 0,
                schedule_stats.loc["mean", "Actual_%"]
                if "mean" in schedule_stats.index
                else 0,
                schedule_stats.loc["mean", "SPI"]
                if "mean" in schedule_stats.index
                else 0,
                cost_stats.loc["mean", "CPI"] if "mean" in cost_stats.index else 0,
                sum_BC,
                sum_AC,
                sum_FC,
                sum_EV,
                sum_PV,
                sum_CV,
                sum_delay_days,
                avg_delay,
                num_delayed,
            ],
        }
    )

    # ==========================================
    # WRITE TO MARKDOWN
    # ==========================================
    print(f"Generating Markdown file at {output_md}...")
    with open(output_md, "w", encoding="utf-8") as f:
        f.write("# Power BI Dataset Exploration Report\n\n")
        f.write(
            "This document summarizes the dataset structures, key metrics, and exploratory analysis to guide the creation of the Power BI dashboard.\n\n"
        )

        f.write("## 1. High-Level Metrics Summary\n")
        f.write(metrics_summary.to_markdown(index=False) + "\n\n")

        f.write("## 2. Table Structures & Columns\n")
        for sheet, info in summary.items():
            f.write(
                f"- **{sheet}**: Rows: {info['shape'][0]}, Columns: {info['shape'][1]}\n"
            )
        f.write("\n")

        f.write("## 3. Cost & Schedule Health (EVM)\n")
        f.write(f"- **Total Budget Cost (BAC)**: ${sum_BC:,.2f}\n")
        f.write(f"- **Total Actual Cost (AC)**: ${sum_AC:,.2f}\n")
        f.write(f"- **Total Earned Value (EV)**: ${sum_EV:,.2f}\n")
        f.write(f"- **Total Cost Variance (CV)**: ${sum_CV:,.2f}\n")
        f.write(
            f"- **CPI Distribution**: `<1` ({cpi_counts['<1']}), `=1` ({cpi_counts['=1']}), `>1` ({cpi_counts['>1']})\n"
        )
        f.write(
            f"- **SPI Distribution**: `<1` ({spi_counts['<1']}), `=1` ({spi_counts['=1']}), `>1` ({spi_counts['>1']})\n\n"
        )

        f.write("### Cost Descriptive Stats\n")
        f.write(cost_stats.to_markdown() + "\n\n")

        f.write("## 4. Schedule Details & Delays\n")
        f.write(f"- **Total Delayed Elements**: {num_delayed}\n")
        f.write(f"- **Total Delay Days**: {sum_delay_days}\n")
        f.write(f"- **Average Delay (All Elements)**: {avg_delay:.2f} days\n")
        f.write(
            f"- **Average Delay (Delayed Elements Only)**: {avg_delay_delayed:.2f} days\n\n"
        )

        f.write("### Schedule Status Breakdown\n")
        f.write(schedule_status_counts.to_frame().to_markdown() + "\n\n")

        f.write("### Forecast vs Planned Finish Analysis\n")
        f.write(f"- Elements Forecasted Delayed: **{num_fc_delayed}**\n")
        f.write(f"- Elements Forecasted Ahead: **{num_fc_ahead}**\n")
        f.write(f"- Elements On Schedule: **{num_fc_same}**\n\n")

        f.write("## 5. Risk, Quality, and Safety\n")
        f.write(
            f"- **Total Risks**: {num_risks} (High Risk / Score > 10: **{high_risk_count}**)\n"
        )
        f.write(f"- **Total Quality NCRs**: {num_quality}\n")
        f.write(f"- **Total Safety Incidents**: {num_safety}\n\n")

        f.write("### Risk Categories\n")
        f.write(risk_category_counts.to_frame().to_markdown() + "\n\n")

        f.write("### Incident & NCR Severities\n")
        f.write("**Safety Severity:**\n\n")
        f.write(safety_severity.to_frame().to_markdown() + "\n\n")
        f.write("**Quality Severity:**\n\n")
        f.write(quality_severity.to_frame().to_markdown() + "\n\n")

        f.write("## 6. Weather Impact\n")
        f.write("### Weather Distribution\n")
        f.write(weather_counts.to_frame().to_markdown() + "\n\n")
        f.write("### Weather Stats\n")
        f.write(weather_stats.to_markdown() + "\n\n")

        f.write("## 7. Data Quality (Missing Values)\n")
        f.write("### Actual Start & Finish Nulls\n")
        f.write(
            actual_dates_nulls.to_frame()
            .rename(columns={0: "Missing Count"})
            .to_markdown()
            + "\n\n"
        )

        f.write("### General Missing Data Summary (Top Tables)\n")
        for sheet in ["ScheduleTable", "QualityTable", "ElementsTable"]:
            if sheet in missing_summary:
                f.write(f"**{sheet}**:\n")
                # Filter out columns with 0 nulls for cleaner reporting
                nulls = missing_summary[sheet]
                nulls = nulls[nulls > 0]
                if not nulls.empty:
                    f.write(
                        nulls.to_frame()
                        .rename(columns={0: "Missing Count"})
                        .to_markdown()
                        + "\n\n"
                    )
                else:
                    f.write("- No missing values.\n\n")

    print(f"Success! Report saved to {output_md}")


if __name__ == "__main__":
    main()
