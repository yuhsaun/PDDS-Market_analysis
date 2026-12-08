from dash import Dash, html, dcc, Input, Output

from prototypes.tina_revenue_dash import create_revenue_figure
from prototypes.amelia_heatmap_dash import create_heatmap_figure
from prototypes.ning_time_dash import create_hour_figure
from prototypes.ning_time import DAY_TYPES

# Initialize Dash
app = Dash(__name__)
server = app.server

# Dashboard layout
app.layout = html.Div([

    # Dashboard title
    html.H1(
        "2025 Supermarket Sales & Market Basket Analysis",
        style={"fontSize": "28px"}
    ),

    # Global month filter
    html.Label("Select Month"),

    dcc.Dropdown(
        id="month-dropdown",
        options=[
            {"label": "All Months", "value": "All"}
        ] + [
            {"label": f"2025-{m:02d}",
             "value": f"2025-{m:02d}"}
            for m in range(1, 13)
        ],
        value="All",
        clearable=False,
        style={"width": "250px"}
    ),

    # Summary section (add later)
    html.Div(id="summary-section"),

    html.Br(),

    # Main dashboard
    html.Div([

        # Left column: Product Revenue
        html.Div([

            dcc.Graph(
                id="revenue-chart",
                clear_on_unhover=True
            )

        ], style={
            "flex": 50,
            "minWidth": 0,
            "border": "1px solid #dddddd",
            "borderRadius": "8px"
        }),

        # Right column
        html.Div([

            # Market Basket Analysis
            html.Div([

                dcc.Graph(id="heatmap-chart")

            ], style={
                "border": "1px solid #dddddd",
                "borderRadius": "8px"
            }),

            # Promotion Timing (revenue by hour)
            html.Div([

                # Day filter for this chart
                html.Div([
                    dcc.Dropdown(
                        id="hour-day-filter",
                        options=[{"label": d, "value": d} for d in DAY_TYPES],
                        value="All days",
                        clearable=False,
                        style={"width": "140px", "fontSize": "13px"}
                    )
                ], style={"padding": "10px 10px 0 10px"}),

                dcc.Graph(id="hour-chart")

            ], style={
                "border": "1px solid #dddddd",
                "borderRadius": "8px"
            })

        ], style={
            "flex": 50,
            "minWidth": 0,
            "display": "flex",
            "flexDirection": "column",
            "gap": "12px"
        })

    ], style={
        "display": "flex",
        "gap": "12px",
        "alignItems": "stretch"
    })

], style={
    "padding": "20px",
    "fontFamily": "Arial, sans-serif"
})


# Update revenue chart
@app.callback(
    Output("revenue-chart", "figure"),
    Input("month-dropdown", "value"),
    Input("revenue-chart", "hoverData")
)
def update_revenue(selected_month, hover_data):

    fig = create_revenue_figure(selected_month, hover_data)

    fig.update_layout(
        height=662,
        margin={"l": 20, "r": 25, "t": 65, "b": 50},
        title_font_size=16,
        yaxis_title=None,
        bargap=0.25
    )

    fig.update_yaxes(
        tickfont={"size": 11},
        automargin=True
    )

    return fig


# Update heatmap
@app.callback(
    Output("heatmap-chart", "figure"),
    Input("month-dropdown", "value")
)
def update_dashboard(selected_month):

    heatmap_fig = create_heatmap_figure(selected_month)

    # -----------------------------
    # Market Basket Heatmap
    # -----------------------------

    # Fit the heatmap into the dashboard (labels, hover text and colours
    # are set in prototypes/amelia_heatmap_dash.py)
    heatmap_fig.update_layout(
        height=470,
        margin={"l": 20, "r": 30, "t": 70, "b": 20},
        title_font_size=16
    )

    heatmap_fig.update_xaxes(
        tickfont={"size": 10},
        automargin=True,
        showgrid=False
    )

    heatmap_fig.update_yaxes(
        tickfont={"size": 10},
        automargin=True,
        showgrid=False
    )

    heatmap_fig.update_traces(
        colorbar={"thickness": 12, "len": 0.85},
        selector={"type": "heatmap"}
    )

    return heatmap_fig


# Update promotion timing chart
@app.callback(
    Output("hour-chart", "figure"),
    Input("month-dropdown", "value"),
    Input("hour-day-filter", "value")
)
def update_hour_chart(selected_month, day_type):

    hour_fig = create_hour_figure(selected_month, day_type)

    hour_fig.update_layout(
        height=300,
        margin={"l": 60, "r": 20, "t": 60, "b": 50},
        title_font_size=14
    )

    return hour_fig


# Run application
if __name__ == "__main__":
    app.run(debug=True)