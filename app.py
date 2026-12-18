import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, html, dcc, dash_table, Input, Output

# =====================================================================
# 1. LOAD DATA
# =====================================================================
HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "data", "cleaned_staff_rent.csv")

df = pd.read_csv(DATA_PATH)

RENT_COL = "annual_rent_ngn"

# Convert truly numeric columns
NUMERIC_COLS = [
    RENT_COL,
    "raw_rent_ngn",
    "personal_contribution_ngn",
    "distance_km",
    "travel_time_mins",
    "electricity_hours_per_day",
    "num_rooms",
    "num_occupants",
    "num_contributors",
]
for col in NUMERIC_COLS:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Trim whitespace on key text columns
TEXT_COLS = [
    "area",
    "house_type",
    "staff_category",
    "water_status",
    "transport_mode",
    "overall_satisfaction",
    "rent_value_satisfaction",
    "prefer_uni_housing",
    "main_challenge",
]
for col in TEXT_COLS:
    if col in df.columns:
        df[col] = df[col].astype("string").str.strip()


def unique_options(frame: pd.DataFrame, col: str) -> list[str]:
    if col not in frame.columns:
        return []
    return sorted(frame[col].dropna().astype(str).unique().tolist())


AREAS = unique_options(df, "area")
HOUSE_TYPES = unique_options(df, "house_type")
STAFF_CATS = unique_options(df, "staff_category")

# Hide respondent_id from the public table
TABLE_COLS = [
    c
    for c in [
        "staff_category",
        "area",
        "house_type",
        "num_rooms",
        "annual_rent_ngn",
        "distance_km",
        "travel_time_mins",
        "water_status",
        "electricity_hours_per_day",
        "overall_satisfaction",
        "rent_value_satisfaction",
        "prefer_uni_housing",
        "main_challenge",
    ]
    if c in df.columns
]

# Styling palette
PRIMARY = "#1B4965"
ACCENT = "#D96B27"
BG_PAGE = "#F4F6F9"
BG_CARD = "#FFFFFF"
BG_FINDING = "#EEF4F8"
TEXT_MUTED = "#5A6778"
COLOR_SEQ = ["#1B4965", "#2C7DA0", "#D96B27", "#52796F", "#8D6E63", "#5C6BC0"]


# =====================================================================
# 2. HELPERS
# =====================================================================
def fmt_ngn(value) -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return f"₦{value:,.0f}"


def empty_figure(message: str = "No records match the current filters.") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=14, color=TEXT_MUTED),
    )
    fig.update_layout(
        template="plotly_white",
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        margin=dict(l=20, r=20, t=40, b=20),
        height=320,
    )
    return fig


def style_fig(fig: go.Figure, title: str, height: int = 340) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        title=dict(text=title, font=dict(size=15, color=PRIMARY), x=0.01),
        margin=dict(l=55, r=25, t=55, b=50),
        height=height,
        legend=dict(orientation="h", yanchor="bottom", y=-0.28, xanchor="center", x=0.5),
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=12, color="#1F2933"),
    )
    return fig


def kpi_card(label: str, value_id: str, subtitle: str) -> html.Div:
    return html.Div(
        style={
            "backgroundColor": BG_CARD,
            "borderRadius": "10px",
            "padding": "16px 20px",
            "boxShadow": "0 1px 4px rgba(0,0,0,0.08)",
            "borderTop": f"4px solid {PRIMARY}",
            "flex": "1 1 200px",
            "minWidth": "190px",
        },
        children=[
            html.Div(
                label,
                style={"fontSize": "12px", "color": TEXT_MUTED, "fontWeight": "600", "textTransform": "uppercase"},
            ),
            html.Div(id=value_id, style={"fontSize": "26px", "fontWeight": "700", "color": PRIMARY, "margin": "6px 0 4px"}),
            html.Div(subtitle, style={"fontSize": "12px", "color": TEXT_MUTED}),
        ],
    )


def chart_card(title: str, finding_id: str, graph_id: str) -> html.Div:
    return html.Div(
        style={
            "backgroundColor": BG_CARD,
            "borderRadius": "10px",
            "padding": "16px 18px",
            "boxShadow": "0 1px 4px rgba(0,0,0,0.08)",
            "flex": "1 1 480px",
            "minWidth": "300px",
        },
        children=[
            html.H3(title, style={"margin": "0 0 8px", "fontSize": "15px", "color": PRIMARY}),
            html.Div(
                id=finding_id,
                style={
                    "backgroundColor": BG_FINDING,
                    "borderLeft": f"4px solid {ACCENT}",
                    "padding": "8px 12px",
                    "borderRadius": "4px",
                    "fontSize": "13px",
                    "color": "#1F2933",
                    "marginBottom": "10px",
                },
            ),
            dcc.Graph(id=graph_id, config={"displayModeBar": True}),
        ],
    )


# =====================================================================
# 3. LAYOUT
# =====================================================================
app = Dash(__name__, title="SEN 381 Group 3 | Veritas Staff Off-Campus Rent Dashboard")
server = app.server  # Required for `gunicorn app:server` on Render

app.layout = html.Div(
    style={"backgroundColor": BG_PAGE, "minHeight": "100vh", "fontFamily": "Inter, Segoe UI, Arial, sans-serif"},
    children=[
        # Header
        html.Div(
            style={"backgroundColor": PRIMARY, "color": "#FFFFFF", "padding": "22px 32px", "marginBottom": "20px"},
            children=[
                html.H1(
                    "Veritas University Staff Off-Campus Rent Dashboard",
                    style={"margin": "0 0 6px", "fontSize": "25px", "fontWeight": "700"},
                ),
                html.P(
                    "SEN 381 Group 3 — Interactive view of annual rent, commute distance, electricity supply, "
                    "and housing categories (currently loaded with anonymized test dataset: data/cleaned_staff_rent.csv).",
                    style={"margin": 0, "fontSize": "13.5px", "color": "#DDE7F0"},
                ),
            ],
        ),
        # Main container
        html.Div(
            style={"maxWidth": "1260px", "margin": "0 auto", "padding": "0 20px 40px"},
            children=[
                # KPI Row
                html.Div(
                    style={"display": "flex", "flexWrap": "wrap", "gap": "14px", "marginBottom": "18px"},
                    children=[
                        kpi_card("Respondents", "kpi-count", "Records in current filter"),
                        kpi_card("Median Annual Rent", "kpi-median-rent", "annual_rent_ngn (₦)"),
                        kpi_card("Median Distance", "kpi-median-dist", "One-way commute (km)"),
                        kpi_card("Median Electricity", "kpi-median-elec", "Reported hours/day"),
                    ],
                ),
                # Filters
                html.Div(
                    style={
                        "backgroundColor": BG_CARD,
                        "borderRadius": "10px",
                        "padding": "16px 20px",
                        "boxShadow": "0 1px 4px rgba(0,0,0,0.08)",
                        "marginBottom": "20px",
                    },
                    children=[
                        html.Div(
                            "Filter Data (leave blank to include all)",
                            style={"fontSize": "13px", "fontWeight": "700", "color": PRIMARY, "marginBottom": "10px"},
                        ),
                        html.Div(
                            style={"display": "flex", "flexWrap": "wrap", "gap": "16px"},
                            children=[
                                html.Div(
                                    style={"flex": "1 1 220px"},
                                    children=[
                                        html.Label("Area", style={"fontSize": "12px", "color": TEXT_MUTED, "fontWeight": "600"}),
                                        dcc.Dropdown(
                                            id="filter-area",
                                            options=[{"label": a, "value": a} for a in AREAS],
                                            value=[],
                                            multi=True,
                                            placeholder="All areas",
                                        ),
                                    ],
                                ),
                                html.Div(
                                    style={"flex": "1 1 220px"},
                                    children=[
                                        html.Label("House Type", style={"fontSize": "12px", "color": TEXT_MUTED, "fontWeight": "600"}),
                                        dcc.Dropdown(
                                            id="filter-house",
                                            options=[{"label": h, "value": h} for h in HOUSE_TYPES],
                                            value=[],
                                            multi=True,
                                            placeholder="All house types",
                                        ),
                                    ],
                                ),
                                html.Div(
                                    style={"flex": "1 1 220px"},
                                    children=[
                                        html.Label("Staff Category", style={"fontSize": "12px", "color": TEXT_MUTED, "fontWeight": "600"}),
                                        dcc.Dropdown(
                                            id="filter-staff",
                                            options=[{"label": s, "value": s} for s in STAFF_CATS],
                                            value=[],
                                            multi=True,
                                            placeholder="All staff categories",
                                        ),
                                    ],
                                ),
                            ],
                        ),
                    ],
                ),
                # Row 1: Matches 01 & 02 in eda_charts
                html.Div(
                    style={"display": "flex", "flexWrap": "wrap", "gap": "18px", "marginBottom": "18px"},
                    children=[
                        chart_card("1. Annual Rent Distribution", "finding-1", "chart-1"),
                        chart_card("2. Rent by House Type", "finding-2", "chart-2"),
                    ],
                ),
                # Row 2: Matches 03 & 04 in eda_charts
                html.Div(
                    style={"display": "flex", "flexWrap": "wrap", "gap": "18px", "marginBottom": "18px"},
                    children=[
                        chart_card("3. Rent by Area", "finding-3", "chart-3"),
                        chart_card("4. Staff Category Counts", "finding-4", "chart-4"),
                    ],
                ),
                # Row 3: Matches 05 & 06 in eda_charts
                html.Div(
                    style={"display": "flex", "flexWrap": "wrap", "gap": "18px", "marginBottom": "20px"},
                    children=[
                        chart_card("5. Distance vs. Annual Rent", "finding-5", "chart-5"),
                        chart_card("6. Electricity Hours vs. Annual Rent", "finding-6", "chart-6"),
                    ],
                ),
                # Browsable Anonymized Table
                html.Div(
                    style={
                        "backgroundColor": BG_CARD,
                        "borderRadius": "10px",
                        "padding": "18px 20px",
                        "boxShadow": "0 1px 4px rgba(0,0,0,0.08)",
                    },
                    children=[
                        html.H3("Anonymized Staff Rent Table", style={"margin": "0 0 12px", "fontSize": "16px", "color": PRIMARY}),
                        dash_table.DataTable(
                            id="data-table",
                            columns=[{"name": c.replace("_", " ").title(), "id": c} for c in TABLE_COLS],
                            data=[],
                            page_size=10,
                            sort_action="native",
                            filter_action="native",
                            style_table={"overflowX": "auto"},
                            style_header={
                                "backgroundColor": PRIMARY,
                                "color": "#FFFFFF",
                                "fontWeight": "600",
                                "fontSize": "12px",
                            },
                            style_cell={
                                "fontSize": "12px",
                                "padding": "8px 10px",
                                "textAlign": "left",
                                "maxWidth": "220px",
                                "overflow": "hidden",
                                "textOverflow": "ellipsis",
                            },
                        ),
                    ],
                ),
            ],
        ),
    ],
)


# =====================================================================
# 4. CALLBACKS
# =====================================================================
@app.callback(
    Output("kpi-count", "children"),
    Output("kpi-median-rent", "children"),
    Output("kpi-median-dist", "children"),
    Output("kpi-median-elec", "children"),
    Output("finding-1", "children"),
    Output("chart-1", "figure"),
    Output("finding-2", "children"),
    Output("chart-2", "figure"),
    Output("finding-3", "children"),
    Output("chart-3", "figure"),
    Output("finding-4", "children"),
    Output("chart-4", "figure"),
    Output("finding-5", "children"),
    Output("chart-5", "figure"),
    Output("finding-6", "children"),
    Output("chart-6", "figure"),
    Output("data-table", "data"),
    Input("filter-area", "value"),
    Input("filter-house", "value"),
    Input("filter-staff", "value"),
)
def update_dashboard(areas, house_types, staff_cats):
    sel = df.copy()
    if areas:
        sel = sel[sel["area"].isin(areas)]
    if house_types:
        sel = sel[sel["house_type"].isin(house_types)]
    if staff_cats:
        sel = sel[sel["staff_category"].isin(staff_cats)]

    n = len(sel)
    kpi_n = f"{n:,}"
    kpi_rent = fmt_ngn(sel[RENT_COL].median()) if n else "N/A"
    kpi_dist = f"{sel['distance_km'].median():.1f} km" if n and sel["distance_km"].notna().any() else "N/A"
    kpi_elec = (
        f"{sel['electricity_hours_per_day'].median():.1f} hrs"
        if n and sel["electricity_hours_per_day"].notna().any()
        else "N/A"
    )

    # 1. Annual Rent Distribution
    if n and sel[RENT_COL].notna().any():
        r_min, r_max = sel[RENT_COL].min(), sel[RENT_COL].max()
        f1 = f"Annual rent ranges from {fmt_ngn(r_min)} to {fmt_ngn(r_max)} (median: {fmt_ngn(sel[RENT_COL].median())})."
        fig1 = px.histogram(
            sel,
            x=RENT_COL,
            nbins=min(8, max(3, n)),
            color_discrete_sequence=[PRIMARY],
            labels={RENT_COL: "Annual Rent (₦)"},
        )
        fig1.update_xaxes(tickprefix="₦", tickformat=",.0f")
        fig1 = style_fig(fig1, "Distribution of Annual Rent (₦)")
    else:
        f1, fig1 = "No rent records in view.", empty_figure()

    # 2. Rent by House Type
    if n and sel["house_type"].notna().any():
        g2 = sel.groupby("house_type", as_index=False)[RENT_COL].median().sort_values(RENT_COL, ascending=False)
        f2 = f"Highest median rent: {g2.iloc[0]['house_type']} ({fmt_ngn(g2.iloc[0][RENT_COL])})."
        fig2 = px.bar(
            g2,
            x="house_type",
            y=RENT_COL,
            color="house_type",
            color_discrete_sequence=COLOR_SEQ,
            labels={"house_type": "House Type", RENT_COL: "Median Annual Rent (₦)"},
        )
        fig2.update_yaxes(tickprefix="₦", tickformat=",.0f")
        fig2 = style_fig(fig2, "Median Annual Rent by House Type")
    else:
        f2, fig2 = "No house type records in view.", empty_figure()

    # 3. Rent by Area
    if n and sel["area"].notna().any():
        g3 = sel.groupby("area", as_index=False)[RENT_COL].median().sort_values(RENT_COL, ascending=False)
        f3 = f"Highest median rent area: {g3.iloc[0]['area']} ({fmt_ngn(g3.iloc[0][RENT_COL])})."
        fig3 = px.bar(
            g3,
            x="area",
            y=RENT_COL,
            color="area",
            color_discrete_sequence=COLOR_SEQ,
            labels={"area": "Area", RENT_COL: "Median Annual Rent (₦)"},
        )
        fig3.update_yaxes(tickprefix="₦", tickformat=",.0f")
        fig3 = style_fig(fig3, "Median Annual Rent by Area")
    else:
        f3, fig3 = "No area records in view.", empty_figure()

    # 4. Staff Category Counts
    if n and sel["staff_category"].notna().any():
        g4 = sel["staff_category"].value_counts().reset_index()
        g4.columns = ["staff_category", "count"]
        f4 = f"Most common category: {g4.iloc[0]['staff_category']} ({int(g4.iloc[0]['count'])} records)."
        fig4 = px.bar(
            g4,
            x="staff_category",
            y="count",
            color="staff_category",
            color_discrete_sequence=[PRIMARY, ACCENT],
            labels={"staff_category": "Staff Category", "count": "Count"},
        )
        fig4 = style_fig(fig4, "Respondent Counts by Staff Category")
    else:
        f4, fig4 = "No staff category records in view.", empty_figure()

    # 5. Distance vs Rent
    if n and sel[["distance_km", RENT_COL]].dropna().shape[0] >= 1:
        q5 = sel.dropna(subset=["distance_km", RENT_COL])
        corr = q5["distance_km"].corr(q5[RENT_COL]) if len(q5) >= 2 else None
        corr_txt = f" (r = {corr:.2f})" if corr is not None and pd.notna(corr) else ""
        f5 = f"Median distance is {q5['distance_km'].median():.1f} km{corr_txt}."
        fig5 = px.scatter(
            q5,
            x="distance_km",
            y=RENT_COL,
            color="area",
            hover_data=["house_type", "staff_category", "travel_time_mins"],
            color_discrete_sequence=COLOR_SEQ,
            labels={"distance_km": "Distance (km)", RENT_COL: "Annual Rent (₦)", "area": "Area"},
        )
        fig5.update_yaxes(tickprefix="₦", tickformat=",.0f")
        fig5 = style_fig(fig5, "Commute Distance vs. Annual Rent")
    else:
        f5, fig5 = "Insufficient distance/rent data.", empty_figure()

    # 6. Electricity vs Rent
    if n and sel[["electricity_hours_per_day", RENT_COL]].dropna().shape[0] >= 1:
        q6 = sel.dropna(subset=["electricity_hours_per_day", RENT_COL])
        corr = q6["electricity_hours_per_day"].corr(q6[RENT_COL]) if len(q6) >= 2 else None
        corr_txt = f" (r = {corr:.2f})" if corr is not None and pd.notna(corr) else ""
        f6 = f"Median electricity is {q6['electricity_hours_per_day'].median():.1f} hrs/day{corr_txt}."
        fig6 = px.scatter(
            q6,
            x="electricity_hours_per_day",
            y=RENT_COL,
            color="area",
            hover_data=["house_type", "water_status", "main_challenge"],
            color_discrete_sequence=COLOR_SEQ,
            labels={"electricity_hours_per_day": "Electricity (hrs/day)", RENT_COL: "Annual Rent (₦)", "area": "Area"},
        )
        fig6.update_yaxes(tickprefix="₦", tickformat=",.0f")
        fig6 = style_fig(fig6, "Daily Electricity Supply vs. Annual Rent")
    else:
        f6, fig6 = "Insufficient electricity/rent data.", empty_figure()

    # Table
    table_data = sel[TABLE_COLS].copy() if n else pd.DataFrame(columns=TABLE_COLS)
    if RENT_COL in table_data.columns:
        table_data[RENT_COL] = table_data[RENT_COL].apply(fmt_ngn)

    return (
        kpi_n,
        kpi_rent,
        kpi_dist,
        kpi_elec,
        f1,
        fig1,
        f2,
        fig2,
        f3,
        fig3,
        f4,
        fig4,
        f5,
        fig5,
        f6,
        fig6,
        table_data.to_dict("records"),
    )


if __name__ == "__main__":
    app.run(debug=True)