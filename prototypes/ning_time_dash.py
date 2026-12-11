from dash import Dash, html, dcc, Input, Output
import plotly.graph_objects as go
from calendar import month_name

# Works both when run on its own (python ning_time_dash.py)
# and when imported by app.py (from prototypes.ning_time_dash import ...)
try:
    from prototypes.ning_time import (
        DAY_TYPES, get_hourly_data, get_hour_summary
    )
except ImportError:
    from ning_time import (
        DAY_TYPES, get_hourly_data, get_hour_summary
    )

# Load data once
df = get_hourly_data()
AVERAGE_COLOR = "#00796B"   # green = average revenue

QUIET_COLOR = "#f4a261"   # orange = one of the quietest hours (promotion opportunity)
BUSY_COLOR = "#6a51a3"    # purple = normal / busy hour


# ---------------------------------------------------------------------------
# Figure: revenue by hour, quietest hours highlighted
# ---------------------------------------------------------------------------
def create_hour_figure(selected_month="All", day_type="All days"):

    summary, average = get_hour_summary(df, selected_month, day_type, "revenue")

    colors = [QUIET_COLOR if q else BUSY_COLOR for q in summary["quiet"]]

    fig = go.Figure(go.Bar(
        x=summary["hour_label"],
        y=summary["revenue"],
        marker_color=colors,
        text=[f"£{v:,.0f}" for v in summary["revenue"]],
        textposition="outside",
        cliponaxis=False,
        customdata=summary[["hour", "revenue", "transactions", "avg_basket"]].values,
        hovertemplate=(
            "<b>%{x} - %{customdata[0]:02d}:59</b><br>"
            "Revenue: £%{customdata[1]:,.2f}<br>"
            "Transactions: %{customdata[2]:,}<br>"
            "Average basket: £%{customdata[3]:,.2f}"
            "<extra></extra>"
        ),
    ))

    # Average line (green, no text on the line itself)
    fig.add_hline(
        y=average,
        line_dash="dash",
        line_color=AVERAGE_COLOR,
        line_width=2,
    )

    # Average label in the top-right corner, above the bars,
    # so it never overlaps the numbers on top of the bars
        # Average label in a box, top-right corner above the bars
    fig.add_annotation(
        text=f"<b>- - Average: £{average:,.0f}</b>",
        xref="paper", yref="paper",
        x=1, y=1.02,
        xanchor="right", yanchor="bottom",
        showarrow=False,
        font={"color": AVERAGE_COLOR, "size": 13},         # light green background
        bordercolor="#000000", 
        borderwidth=1.5,
        borderpad=5,                # space between text and border
    )

    # Extra space above the tallest bar for its number
    max_revenue = summary["revenue"].max()
    fig.update_yaxes(range=[0, max_revenue * 1.15 if max_revenue > 0 else 1])

    month_text = (
        "All Months" if selected_month == "All"
        else month_name[int(selected_month[-2:])]
    )
    fig.update_layout(
        title=f"When Are Sales Lowest? Revenue by Hour ({month_text}, {day_type})",
        xaxis_title="Hour of Day",
        yaxis_title="Revenue (£)",
        template="plotly_white",
        showlegend=False,
        height=450,
    )

    return fig


# ---------------------------------------------------------------------------
# Standalone app (only used when this file is run directly)
# ---------------------------------------------------------------------------
def run_standalone():

    months = ["All"] + sorted(df["month"].unique())

    app = Dash(__name__)

    app.layout = html.Div([
        html.H2("When Should We Run a Promotion?"),

        html.Div([
            html.P(
                "Bars show revenue for each hour of the day. The 3 orange bars are "
                "the quietest hours - good times to run a promotion. The dashed line "
                "shows the average revenue per hour.",
                style={"margin": "0 0 6px 0"}
            ),
            html.P(
                "How to use: choose a month and day type, and hover over a bar "
                "for details.",
                style={"margin": "0"}
            ),
        ], style={
            "backgroundColor": "#f5f7fa",
            "borderLeft": "4px solid #6a51a3",
            "padding": "10px 14px",
            "margin": "10px 0",
            "fontSize": "14px",
        }),

        html.Div([
            html.Div([
                html.Label("Select Month"),
                dcc.Dropdown(
                    id="hour-month-dropdown",
                    options=[
                        {"label": "All months" if m == "All" else m, "value": m}
                        for m in months
                    ],
                    value="All",
                    clearable=False,
                    style={"width": "200px"}
                ),
            ]),
            html.Div([
                html.Label("Days"),
                dcc.Dropdown(
                    id="hour-day-filter",
                    options=[{"label": d, "value": d} for d in DAY_TYPES],
                    value="All days",
                    clearable=False,
                    style={"width": "160px"}
                ),
            ]),
        ], style={"display": "flex", "gap": "30px", "alignItems": "flex-end"}),

        dcc.Graph(id="hour-chart"),
    ])

    @app.callback(
        Output("hour-chart", "figure"),
        Input("hour-month-dropdown", "value"),
        Input("hour-day-filter", "value"),
    )
    def update_chart(selected_month, day_type):
        return create_hour_figure(selected_month, day_type)

    app.run(debug=True)


# Run application
if __name__ == "__main__":
    run_standalone()