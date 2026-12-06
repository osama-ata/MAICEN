
PLANNERLY_API_KEY: plly_live_b30ba9391ac1b664ab0b470bc24c9969477f040fe9dafc83764fc96e49cce1c2
PROJECT_TITLE_OR_ID: Sam's
PROJECT_ID: b5f6e4ec-3285-44b3-b7da-36b54f56f4ff
MODEL_ID: c8f70e2f-e626-4182-9738-52b684137092
MODEL_VERSION_ID: 64fa5331-636d-4bcb-ae28-b1a5bd4c6da7
MILESTONE_ID: 85e979d3-0bd4-4fa1-b238-def1046d603b
TASK_STATUS_ID_VERIFIED: 007be0a8-27c4-421b-a68f-4b407807b4d4
SCOPE_ROW_ID: 2b092a9e-b6e9-4f9f-a29d-29e7b707b66f
SCOPE_ROW_TITLE: Adobe block wall systems
SCOPE_TASK_ID: df2ceaa3-107b-44d0-b061-38a7b8afa312
ASSEMBLY_CODE: Ss_25_13_05
ENTITY_TYPE: IfcWall
ELEMENT_CONTEXT: Interior partition walls
COMPANY_WEBSITE_URL: <https://plannerly.com>

I want a professional construction estimate dashboard in a single
self-contained HTML file, built from verified model data in my
Plannerly project. Use the Plannerly External API only; do not
invent quantities.

# Branding (from COMPANY_WEBSITE_URL above)

Before building the dashboard, fetch COMPANY_WEBSITE_URL and pull:

- Primary logo. Prefer in this order:

1. og:image meta tag
2. <link rel="apple-touch-icon">
3. <link rel="icon">
4. The first <img> inside <header> or near the top of <body>
Embed as an inline data URI in the HTML so the dashboard is
fully self-contained.

- Primary brand color. Prefer in this order:

1. CSS custom property containing "primary", "brand", or
"accent" in its name
2. The most-used non-neutral color in inline styles or in
linked stylesheets (ignore #000, #fff, greys < 5% saturation)
3. The dominant non-neutral color sampled from the logo

- Use the brand color for the header band, primary buttons, and
chart accent. Pick a sensible darker / lighter variant for
hover / secondary states.
- If any extraction fails, fall back gracefully to a clean navy
(#0f172a) and a single accent (#1d4ed8) and note this in the
provenance panel.

# Plannerly API

- Key: PLANNERLY_API_KEY (from the block above)
- Base: <https://api.plannerly.com/external/v1>
- Docs: <https://api.plannerly.com/external/docs>
- Auth header: Authorization: Bearer <PLANNERLY_API_KEY>

# Project resolution

- Project: PROJECT_TITLE_OR_ID = Sam's
If a title is given, list projects via GET /projects and match.
The in-app URL slug is NOT the API project ID; resolve via API.
Expected API project ID: b5f6e4ec-3285-44b3-b7da-36b54f56f4ff.

# Soft-release endpoint (not in the public docs)

POST /external/v1/projects/:project_id/model-values/query

- Read-only query, same Bearer auth.
- Provide exactly ONE of: model_id OR model_version_id.
- Provide AT LEAST ONE scope filter: scope_task_ids, scope_row_ids,
or both milestone_id + task_status_id.
- Set element_status: "correct" and
match_mode: "all_requirements_correct". This is what
"verified quantities" means - only elements where every
requested requirement passed the model check.
- requested_properties match information requirement TITLES
(case-sensitive). Pull exact titles from
/projects/:id/information-requirements first.
- property_filters example:
{"Assembly code": {"operator":"equals","value":"<ASSEMBLY_CODE>"}}
- Paginate via pagination.cursor until has_more is false.

Use these hardcoded scope anchors from known project data:

- scope_row_ids includes: 2b092a9e-b6e9-4f9f-a29d-29e7b707b66f
- scope_task_ids includes: df2ceaa3-107b-44d0-b061-38a7b8afa312
- entity type constraint: IfcWall

# Discovery sequence (run, don't guess)

1. GET /projects -> find the project ID.
2. GET /projects/:id/models and /projects/:id/models/:mid/model_versions ->
pick a version where model_indexed is true.
3. GET /projects/:id/milestones and /task-statuses -> capture IDs
and milestone start_date / end_date (used for the timeline).
4. GET /projects/:id/scope-rows then GET /projects/:id/scope-tasks filtered by scope_row_id + milestone/status
-> find tasks that hold the ASSEMBLY_CODE target.
5. GET /projects/:id/information-requirements -> capture EXACT
requirement titles.
6. POST .../model-values/query and paginate fully.

# Data to compute

- Group elements by: Type Name, Fire Rating, Acoustic Rating
(using the actual requirement titles from step 5).
- Sum Area and Volume per group; keep an element count per group.
- Values arrive as strings with units (e.g. "60.506 ft^2"). Parse
the leading number; keep the unit from the response.
- Sanity check: every overall_status must be "correct", every
Assembly Code must equal ASSEMBLY_CODE, and entity type must equal ENTITY_TYPE.
Re-query if not.

# Dashboard requirements (single HTML file)

Title the report using ELEMENT_CONTEXT. Sections in order:

1) Branded header showing the COMPANY_WEBSITE_URL logo on the left,
the project / model / version / milestone / scope row on the
right, styled with the extracted brand color.

2) KPI cards: verified element count, total area, total volume,
base estimate cost, risk-adjusted total.

3) Estimate table grouped by Type / Fire / Acoustic with editable
unit-rate inputs ($/area). Subtotals recalc live.

4) Risk slider

- Range 0% to 30% contingency, default 10%, step 1%.
- Live label: "Risk allowance: X% -> $Y contingency".
- Risk-adjusted total = base estimate * (1 + risk%).
- One source of truth - the slider drives the KPI risk-adjusted
total AND the cash-flow scenarios AND the EVM PV baseline.

1) Cash flow - three scenarios A, B, C

- Total project duration: derive from milestone start_date and
end_date. If unavailable or zero, default to 12 months and
show an editable Duration field. Show the timeline as N
equal periods (months by default).
- Total spend in every scenario = risk-adjusted total.
- Distribution per scenario:
A "Front-loaded / Aggressive": cumulative fractions
weighted to the first third
(~0.20, 0.45, 0.70, 0.85, 0.95, 1.00).
B "Baseline / S-curve": classic S-curve, ~10% mobilization,
~80% middle, ~10% closeout. Cumulative beta(2,2) shape.
C "Back-loaded / Conservative": weighted to the last third
(~0.05, 0.15, 0.30, 0.55, 0.80, 1.00).
Implement each as a deterministic function of period index
so the final period cumulative always equals 100%.
- Render as ONE line chart (Chart.js) with three cumulative
cost curves, X = period (label with calendar months if dates
are known), Y = cumulative $. Toggle chips above the chart
show/hide each scenario. A small monthly-spend table below
shows Period | A | B | C.

1) Earned Value Management

- Treat Scenario B as the Planned Value (PV) baseline.
- Live inputs:
- Status date selector (defaults to today clamped within
project span; if the timeline is in the future, default
to 30% through the timeline).
- % complete (0-100, default 0).
- Actual cost to date $ (numeric, default 0).
- Compute at the status date:
BAC = risk-adjusted total
PV = BAC *(Scenario B cumulative fraction at status date)
EV = BAC* (% complete / 100)
AC = actual cost input
CV = EV - AC
SV = EV - PV
CPI = EV / AC (guard divide-by-zero)
SPI = EV / PV (guard divide-by-zero)
EAC = BAC / CPI (when CPI > 0, else BAC)
ETC = EAC - AC
VAC = BAC - EAC
- Chart (Chart.js, single line chart):
- PV: full Scenario B S-curve, solid.
- EV: from start to status date, solid.
- AC: from start to status date, solid.
- EAC projection: dashed line from status date to end,
extrapolated as PV * (AC / EV) (or BAC if EV = 0).
- KPI strip beneath the chart for CV, SV, CPI, SPI, EAC, VAC
with green / red coloring based on sign.

1) Provenance panel: project ID, model + version, milestone, task,
scope row, every API filter used, requirements_recheck_needed,
API generated_at timestamp, AND a Branding line noting the
logo source URL, the extracted primary color hex, and whether
the fallback colors were used.

Use Chart.js from
<https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js>

# Quality bar (do not skip)

- Cross-check aggregated count / area / volume against the raw
API response before reporting done.
- Verify the cumulative scenario curves each end at exactly the
risk-adjusted total (rounding-tolerant) and that moving the risk
slider live-updates every dependent value (KPIs, scenario chart,
EVM PV curve, EVM KPI strip).
- TEST that the HTML actually renders. A SyntaxError in inline JS
aborts the whole script silently and leaves every dynamic value
blank. Load the finished file in jsdom or a headless browser
and assert KPIs, the estimate row(s), and the EVM KPI strip all
populated, and that the risk slider changes the total.
- Avoid reserved / global identifiers at script top level. In
browsers, `const top = ...`, `const name = ...`,
`const status = ...`, `const parent = ...`,
`const length = ...` collide with window properties and throw
SyntaxError before any code runs. Rename to topN, displayName,
etc.
- Unit rates and contingency are indicative - make them editable,
label them as indicative, and recalc live. Never invent
quantities; only use values returned by the API.
