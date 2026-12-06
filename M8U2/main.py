import numpy as np
import pandas as pd
from dash import Dash, Input, Output, dcc, html, dash_table
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go


FILE_PATH = "PTAP_IFC_PowerBI_Dataset_Student.xlsx"


def load_data():
    xls = pd.ExcelFile(FILE_PATH)
    elements = xls.parse("ElementsTable")
    schedule = xls.parse("ScheduleTable")
    cost = xls.parse("CostTable")
    risks = xls.parse("RisksTable")
    quality = xls.parse("QualityTable")
    safety = xls.parse("SafetyTable")
    weather = xls.parse("WeatherTable")

    dims = elements[
        ["ElementKey", "Contractor", "Discipline", "Level", "Category"]
    ].copy()
    cost = cost.merge(dims, on="ElementKey", how="left")
    schedule = schedule.merge(dims, on="ElementKey", how="left")

    quality = quality.merge(dims, on="ElementKey", how="left")
    safety = safety.merge(dims, on="ElementKey", how="left")
    risks = risks.merge(dims, on="ElementKey", how="left")

    schedule["SPI_Status"] = np.where(
        schedule["SPI"] > 1,
        "Ahead",
        np.where(schedule["SPI"] == 1, "On Track", "Behind"),
    )

    weather["Date"] = pd.to_datetime(weather["Date"], errors="coerce")

    return {
        "elements": elements,
        "schedule": schedule,
        "cost": cost,
        "risks": risks,
        "quality": quality,
        "safety": safety,
        "weather": weather,
    }


def metric_block(title, value, subtitle, status_color="#F2F5F7"):
    return dbc.Card(
        dbc.CardBody(
            [
                html.Div(title, style={"fontSize": "0.9rem", "color": "#4B5563"}),
                html.Div(
                    value,
                    style={
                        "fontSize": "1.6rem",
                        "fontWeight": "700",
                        "color": status_color,
                    },
                ),
                html.Div(subtitle, style={"fontSize": "0.8rem", "color": "#6B7280"}),
            ]
        ),
        style={
            "background": "#FFFFFF",
            "border": "1px solid #D1D5DB",
            "borderRadius": "14px",
            "height": "100%",
        },
    )


def recommendation_list(
    cpi, spi, high_risk_count, severe_safety, severe_quality, forecast_overrun_pct
):
    recs = []

    if cpi < 1:
        recs.append(
            (
                "Cost Recovery Sprint",
                "Commercial Manager",
                "Freeze non-critical variations and re-baseline top 10 negative CV elements this week.",
            )
        )

    if spi < 1:
        recs.append(
            (
                "Schedule Compression",
                "Planning Lead",
                "Run 2-week lookahead with constraint burn-down on delayed work fronts.",
            )
        )

    if high_risk_count >= 100:
        recs.append(
            (
                "Risk Mitigation Escalation",
                "Risk Owner Group",
                "Escalate high-score risks to executive board with funded mitigations and due dates.",
            )
        )

    if severe_safety > 20:
        recs.append(
            (
                "Safety Stand-down",
                "HSE Manager",
                "Execute targeted stand-down for high-risk crews and enforce permit compliance audits.",
            )
        )

    if severe_quality > 30:
        recs.append(
            (
                "Quality Containment",
                "QA/QC Lead",
                "Deploy first-time-right checks on repetitive NCR categories by contractor.",
            )
        )

    if forecast_overrun_pct > 5:
        recs.append(
            (
                "Forecast Governance",
                "Project Controls",
                "Introduce weekly EAC challenge sessions to reduce forecast bias and variance drift.",
            )
        )

    if not recs:
        recs.append(
            (
                "Performance Sustainment",
                "Project Director",
                "Maintain current controls and monitor leading indicators for early deviation signals.",
            )
        )

    return recs[:5]


def build_narrative(
    cpi,
    spi,
    delayed_elements,
    high_risk_count,
    severe_safety,
    severe_quality,
    forecast_overrun_pct,
):
    happening = (
        f"Project is schedule-positive overall (SPI {spi:.2f}) but cost-inefficient (CPI {cpi:.2f}) "
        f"with {delayed_elements} delayed elements and forecast overrun at {forecast_overrun_pct:.1f}%."
    )

    why = (
        f"Performance pressure is linked to {high_risk_count} high-score risks, "
        f"{severe_quality} high/critical quality issues, and {severe_safety} medium/high safety incidents."
    )

    next = (
        "Without intervention, the project will likely continue converting schedule gains into higher unit cost "
        "and experience increased rework and risk exposure on critical packages."
    )

    actions = (
        "Prioritize contractor-level cost recovery, high-risk mitigation closure, and field quality/safety containment "
        "with weekly executive control gates."
    )

    return happening, why, next, actions


def compute_filtered(data, contractor, discipline):
    schedule = data["schedule"].copy()
    cost = data["cost"].copy()
    risks = data["risks"].copy()
    quality = data["quality"].copy()
    safety = data["safety"].copy()

    if contractor != "All":
        schedule = schedule[schedule["Contractor"] == contractor]
        cost = cost[cost["Contractor"] == contractor]
        risks = risks[risks["Contractor"] == contractor]
        quality = quality[quality["Contractor"] == contractor]
        safety = safety[safety["Contractor"] == contractor]

    if discipline != "All":
        schedule = schedule[schedule["Discipline"] == discipline]
        cost = cost[cost["Discipline"] == discipline]
        risks = risks[risks["Discipline"] == discipline]
        quality = quality[quality["Discipline"] == discipline]
        safety = safety[safety["Discipline"] == discipline]

    return schedule, cost, risks, quality, safety


def build_figures(schedule, cost, risks, quality, safety, weather):
    fig_schedule = px.histogram(
        schedule,
        x="SPI_Status",
        color="SPI_Status",
        category_orders={"SPI_Status": ["Behind", "On Track", "Ahead"]},
        color_discrete_map={
            "Behind": "#D55E00",
            "On Track": "#E69F00",
            "Ahead": "#009E73",
        },
        title="Schedule Status Distribution",
        template="plotly_white",
    )
    fig_schedule.update_layout(
        margin=dict(l=20, r=20, t=45, b=20), legend_title_text=""
    )

    if not cost.empty:
        top_cost = cost.copy()
        top_cost["AbsVariance"] = top_cost["CostVariance"].abs()
        top_cost = top_cost.sort_values("AbsVariance", ascending=False).head(12)
        top_cost["ElementLabel"] = top_cost["ElementKey"].astype(str)

        fig_cost = go.Figure()
        for idx, row in top_cost.reset_index(drop=True).iterrows():
            fig_cost.add_trace(
                go.Scatter(
                    x=[row["BudgetCost"], row["ActualCost"]],
                    y=[idx, idx],
                    mode="lines",
                    line=dict(color="#9CA3AF", width=3),
                    hoverinfo="skip",
                    showlegend=False,
                )
            )

        fig_cost.add_trace(
            go.Scatter(
                x=top_cost["BudgetCost"],
                y=list(range(len(top_cost))),
                mode="markers",
                marker=dict(color="#0072B2", size=10, symbol="circle"),
                name="Budget Cost",
                hovertemplate=("Element: %{text}<br>Budget: %{x:,.0f}<extra></extra>"),
                text=top_cost["ElementLabel"],
            )
        )
        fig_cost.add_trace(
            go.Scatter(
                x=top_cost["ActualCost"],
                y=list(range(len(top_cost))),
                mode="markers",
                marker=dict(color="#D55E00", size=10, symbol="diamond"),
                name="Actual Cost",
                customdata=np.stack(
                    [top_cost["CostVariance"], top_cost["Contractor"]], axis=-1
                ),
                hovertemplate=(
                    "Element: %{text}<br>Actual: %{x:,.0f}<br>Variance: %{customdata[0]:,.0f}<br>"
                    "Contractor: %{customdata[1]}<extra></extra>"
                ),
                text=top_cost["ElementLabel"],
            )
        )

        fig_cost.update_layout(
            title="Budget vs Actual Cost (Top Variances)",
            template="plotly_white",
            margin=dict(l=20, r=20, t=45, b=20),
            yaxis=dict(
                tickmode="array",
                tickvals=list(range(len(top_cost))),
                ticktext=top_cost["ElementLabel"],
                title="Element",
                autorange="reversed",
            ),
            xaxis=dict(title="Cost"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        )
    else:
        fig_cost = go.Figure()
        fig_cost.update_layout(
            title="Budget vs Actual Cost (Top Variances)",
            template="plotly_white",
            margin=dict(l=20, r=20, t=45, b=20),
        )

    if not risks.empty:
        risk_matrix = (
            risks.groupby(["Impact", "Probability"], dropna=False)["Score"]
            .agg(["mean", "count"])
            .reset_index()
        )
        pivot_avg = risk_matrix.pivot(
            index="Probability", columns="Impact", values="mean"
        ).sort_index()
        pivot_count = risk_matrix.pivot(
            index="Probability", columns="Impact", values="count"
        ).sort_index()

        fig_risk = go.Figure(
            data=go.Heatmap(
                z=pivot_avg.values,
                x=pivot_avg.columns.astype(str),
                y=pivot_avg.index.astype(str),
                customdata=pivot_count.fillna(0).values,
                colorscale="Cividis",
                colorbar=dict(title="Avg Score"),
                hovertemplate=(
                    "Impact: %{x}<br>Probability: %{y}<br>Avg Score: %{z:.2f}<br>"
                    "Risk Count: %{customdata:.0f}<extra></extra>"
                ),
            )
        )
        fig_risk.update_layout(
            title="Risk Matrix (Avg Score by Impact x Probability)",
            template="plotly_white",
            margin=dict(l=20, r=20, t=45, b=20),
            xaxis_title="Impact",
            yaxis_title="Probability",
        )
    else:
        fig_risk = go.Figure()
        fig_risk.update_layout(
            title="Risk Matrix (Avg Score by Impact x Probability)",
            template="plotly_white",
            margin=dict(l=20, r=20, t=45, b=20),
        )

    quality_count = (
        quality.groupby("Severity", dropna=False)["NCR_ID"]
        .count()
        .reset_index(name="Count")
        if not quality.empty
        else pd.DataFrame({"Severity": [], "Count": []})
    )
    fig_quality = px.bar(
        quality_count,
        x="Severity",
        y="Count",
        title="Quality NCR Severity",
        color="Severity",
        template="plotly_white",
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    fig_quality.update_layout(showlegend=False, margin=dict(l=20, r=20, t=45, b=20))

    safety_count = (
        safety.groupby("Severity", dropna=False)["Incident_ID"]
        .count()
        .reset_index(name="Count")
        if not safety.empty
        else pd.DataFrame({"Severity": [], "Count": []})
    )
    fig_safety = px.bar(
        safety_count,
        x="Severity",
        y="Count",
        title="Safety Incident Severity",
        color="Severity",
        template="plotly_white",
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig_safety.update_layout(showlegend=False, margin=dict(l=20, r=20, t=45, b=20))

    weather_line = weather.sort_values("Date").copy()
    if "Rain_mm" in weather_line.columns and not weather_line.empty:
        weather_line = weather_line.dropna(subset=["Date", "Rain_mm"]).copy()
        weather_line["Rain7dAvg"] = weather_line["Rain_mm"].rolling(7).mean()
        fig_weather = go.Figure()
        fig_weather.add_trace(
            go.Bar(
                x=weather_line["Date"],
                y=weather_line["Rain_mm"],
                marker_color="#56B4E9",
                name="Daily Rainfall (mm)",
                opacity=0.8,
            )
        )
        fig_weather.add_trace(
            go.Scatter(
                x=weather_line["Date"],
                y=weather_line["Rain7dAvg"],
                mode="lines",
                line=dict(color="#D55E00", width=2.5),
                name="7-Day Avg",
            )
        )
        fig_weather.update_layout(
            title="Rainfall Trend with 7-Day Average",
            template="plotly_white",
            xaxis_title="Date",
            yaxis_title="Rainfall (mm)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        )
    else:
        fig_weather = go.Figure()
        fig_weather.update_layout(template="plotly_white", title="Weather Trend")
    fig_weather.update_layout(margin=dict(l=20, r=20, t=45, b=20))

    return fig_schedule, fig_cost, fig_risk, fig_quality, fig_safety, fig_weather


def build_app(data):
    app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])

    contractors = ["All"] + sorted(
        [c for c in data["cost"]["Contractor"].dropna().unique().tolist()]
    )
    disciplines = ["All"] + sorted(
        [d for d in data["cost"]["Discipline"].dropna().unique().tolist()]
    )

    app.layout = dbc.Container(
        [
            dbc.Row(
                [
                    dbc.Col(
                        [
                            html.H2(
                                "Decision Intelligence Dashboard | PTAP IFC",
                                style={"color": "#0F172A"},
                            ),
                            html.P(
                                "Executive view linking project performance to risks, quality, safety, and predictive indicators.",
                                style={"color": "#334155"},
                            ),
                        ],
                        width=8,
                    ),
                    dbc.Col(
                        [
                            html.Label("Contractor", style={"color": "#1F2937"}),
                            dcc.Dropdown(
                                id="contractor-filter",
                                options=[{"label": x, "value": x} for x in contractors],
                                value="All",
                                clearable=False,
                            ),
                        ],
                        width=2,
                    ),
                    dbc.Col(
                        [
                            html.Label("Discipline", style={"color": "#1F2937"}),
                            dcc.Dropdown(
                                id="discipline-filter",
                                options=[{"label": x, "value": x} for x in disciplines],
                                value="All",
                                clearable=False,
                            ),
                        ],
                        width=2,
                    ),
                ],
                className="mt-4 mb-3",
            ),
            dbc.Row(id="kpi-row", className="g-3"),
            dbc.Row(
                [
                    dbc.Col(dcc.Graph(id="schedule-chart"), width=4),
                    dbc.Col(dcc.Graph(id="cost-chart"), width=4),
                    dbc.Col(dcc.Graph(id="risk-chart"), width=4),
                ],
                className="mt-3",
            ),
            dbc.Row(
                [
                    dbc.Col(dcc.Graph(id="quality-chart"), width=4),
                    dbc.Col(dcc.Graph(id="safety-chart"), width=4),
                    dbc.Col(dcc.Graph(id="weather-chart"), width=4),
                ],
                className="mt-3",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    html.H4(
                                        "Executive Narrative",
                                        style={"color": "#0F172A"},
                                    ),
                                    html.P(
                                        id="narrative-happening",
                                        style={"color": "#334155"},
                                    ),
                                    html.P(
                                        id="narrative-why", style={"color": "#334155"}
                                    ),
                                    html.P(
                                        id="narrative-next", style={"color": "#334155"}
                                    ),
                                    html.P(
                                        id="narrative-actions",
                                        style={"color": "#1E293B", "fontWeight": "600"},
                                    ),
                                ]
                            ),
                            style={
                                "background": "#FFFFFF",
                                "border": "1px solid #D1D5DB",
                                "borderRadius": "14px",
                            },
                        ),
                        width=7,
                    ),
                    dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    html.H4(
                                        "Recommended Actions",
                                        style={"color": "#0F172A"},
                                    ),
                                    html.Div(id="recommendations-box"),
                                ]
                            ),
                            style={
                                "background": "#FFFFFF",
                                "border": "1px solid #D1D5DB",
                                "borderRadius": "14px",
                                "height": "100%",
                            },
                        ),
                        width=5,
                    ),
                ],
                className="mt-3",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        [
                            html.H4(
                                "Top Cost Overruns by Element",
                                className="mt-4",
                                style={"color": "#0F172A"},
                            ),
                            dash_table.DataTable(
                                id="overrun-table",
                                style_header={
                                    "backgroundColor": "#EEF2F7",
                                    "color": "#111827",
                                    "fontWeight": "bold",
                                    "border": "1px solid #CBD5E1",
                                },
                                style_cell={
                                    "backgroundColor": "#FFFFFF",
                                    "color": "#1F2937",
                                    "border": "1px solid #E5E7EB",
                                    "textAlign": "left",
                                    "padding": "8px",
                                },
                                style_data_conditional=[
                                    {
                                        "if": {
                                            "filter_query": "{CostVariance} < 0",
                                            "column_id": "CostVariance",
                                        },
                                        "color": "#B91C1C",
                                        "fontWeight": "600",
                                    },
                                    {
                                        "if": {
                                            "filter_query": "{CPI} < 1",
                                            "column_id": "CPI",
                                        },
                                        "color": "#92400E",
                                        "fontWeight": "600",
                                    },
                                ],
                                page_size=10,
                            ),
                        ],
                        width=12,
                    )
                ],
                className="mb-5",
            ),
        ],
        fluid=True,
        style={
            "minHeight": "100vh",
            "background": "radial-gradient(circle at 10% 0%, #F8FBFF 0%, #EEF3F8 45%, #E7EDF5 100%)",
            "padding": "0 18px 20px 18px",
        },
    )

    @app.callback(
        [
            Output("kpi-row", "children"),
            Output("schedule-chart", "figure"),
            Output("cost-chart", "figure"),
            Output("risk-chart", "figure"),
            Output("quality-chart", "figure"),
            Output("safety-chart", "figure"),
            Output("weather-chart", "figure"),
            Output("narrative-happening", "children"),
            Output("narrative-why", "children"),
            Output("narrative-next", "children"),
            Output("narrative-actions", "children"),
            Output("recommendations-box", "children"),
            Output("overrun-table", "data"),
            Output("overrun-table", "columns"),
        ],
        [Input("contractor-filter", "value"), Input("discipline-filter", "value")],
    )
    def update_dashboard(contractor, discipline):
        schedule, cost, risks, quality, safety = compute_filtered(
            data, contractor, discipline
        )

        sum_bc = cost["BudgetCost"].sum() if not cost.empty else 0
        sum_ac = cost["ActualCost"].sum() if not cost.empty else 0
        sum_fc = cost["ForecastCost"].sum() if not cost.empty else 0
        sum_ev = cost["EarnedValue"].sum() if not cost.empty else 0
        sum_pv = cost["PlannedValue"].sum() if not cost.empty else 0

        cpi = (sum_ev / sum_ac) if sum_ac else 0
        spi = (sum_ev / sum_pv) if sum_pv else 0
        forecast_overrun_pct = ((sum_fc - sum_bc) / sum_bc * 100) if sum_bc else 0
        delayed_elements = (
            int((schedule["DelayDays"] > 0).sum()) if not schedule.empty else 0
        )
        high_risk_count = int((risks["Score"] > 10).sum()) if not risks.empty else 0
        severe_quality = (
            int(quality[quality["Severity"].isin(["High", "Critical"])].shape[0])
            if not quality.empty
            else 0
        )
        severe_safety = (
            int(safety[safety["Severity"].isin(["Medium", "High"])].shape[0])
            if not safety.empty
            else 0
        )

        cpi_color = "#009E73" if cpi >= 1 else "#D55E00"
        spi_color = "#009E73" if spi >= 1 else "#D55E00"
        overrun_color = "#D55E00" if forecast_overrun_pct > 0 else "#009E73"

        kpi_children = [
            dbc.Col(
                metric_block("CPI", f"{cpi:.2f}", "Target >= 1.00", cpi_color), width=2
            ),
            dbc.Col(
                metric_block("SPI", f"{spi:.2f}", "Target >= 1.00", spi_color), width=2
            ),
            dbc.Col(
                metric_block(
                    "Forecast Overrun",
                    f"{forecast_overrun_pct:.1f}%",
                    "Forecast vs Budget",
                    overrun_color,
                ),
                width=2,
            ),
            dbc.Col(
                metric_block(
                    "Delayed Elements",
                    f"{delayed_elements}",
                    "Elements with DelayDays > 0",
                    "#E69F00",
                ),
                width=2,
            ),
            dbc.Col(
                metric_block(
                    "High Risks", f"{high_risk_count}", "Risk Score > 10", "#CC79A7"
                ),
                width=2,
            ),
            dbc.Col(
                metric_block(
                    "Quality + Safety Alerts",
                    f"{severe_quality + severe_safety}",
                    "High/Critical NCR + Medium/High incidents",
                    "#0072B2",
                ),
                width=2,
            ),
        ]

        fig_schedule, fig_cost, fig_risk, fig_quality, fig_safety, fig_weather = (
            build_figures(
                schedule,
                cost,
                risks,
                quality,
                safety,
                data["weather"],
            )
        )

        happening, why, next_step, actions = build_narrative(
            cpi,
            spi,
            delayed_elements,
            high_risk_count,
            severe_safety,
            severe_quality,
            forecast_overrun_pct,
        )

        recs = recommendation_list(
            cpi,
            spi,
            high_risk_count,
            severe_safety,
            severe_quality,
            forecast_overrun_pct,
        )
        rec_children = [
            html.Div(
                [
                    html.Div(
                        f"{idx}. {r[0]}",
                        style={"color": "#0F172A", "fontWeight": "700"},
                    ),
                    html.Div(
                        f"Owner: {r[1]}",
                        style={"color": "#334155", "fontSize": "0.9rem"},
                    ),
                    html.Div(
                        r[2],
                        style={
                            "color": "#475569",
                            "fontSize": "0.9rem",
                            "marginBottom": "10px",
                        },
                    ),
                ]
            )
            for idx, r in enumerate(recs, start=1)
        ]

        overrun = (
            cost[
                [
                    "ElementKey",
                    "Contractor",
                    "Discipline",
                    "BudgetCost",
                    "ActualCost",
                    "CPI",
                    "CostVariance",
                ]
            ].copy()
            if not cost.empty
            else pd.DataFrame(
                columns=[
                    "ElementKey",
                    "Contractor",
                    "Discipline",
                    "BudgetCost",
                    "ActualCost",
                    "CPI",
                    "CostVariance",
                ]
            )
        )
        overrun = overrun.sort_values("CostVariance").head(10).round(2)

        return (
            kpi_children,
            fig_schedule,
            fig_cost,
            fig_risk,
            fig_quality,
            fig_safety,
            fig_weather,
            f"What is happening: {happening}",
            f"Why it is happening: {why}",
            f"What is likely next: {next_step}",
            f"What actions should be considered: {actions}",
            rec_children,
            overrun.to_dict("records"),
            [{"name": c, "id": c} for c in overrun.columns],
        )

    return app


def main():
    data = load_data()
    app = build_app(data)
    app.run(debug=True)


if __name__ == "__main__":
    main()
