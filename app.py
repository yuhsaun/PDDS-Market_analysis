import dash
dash._dash_renderer._set_react_version("19.2.4")

from calendar import month_name
import dash_mantine_components as dmc
from dash import Dash, html, dcc, Input, Output, ctx

from prototypes.tina_revenue import get_revenue_data
from prototypes.tina_revenue_dash import create_revenue_figure
from prototypes.amelia_heatmap_dash import create_heatmap_figure
from prototypes.ning_time_dash import create_hour_figure
from prototypes.ning_time import DAY_TYPES, get_hourly_data, get_hour_summary


# Data for the summary boxes
revenue_df = get_revenue_data()
hourly_df = get_hourly_data()


# Total revenue of each month
monthly_revenue = revenue_df.groupby("month")["total_revenue"].sum()


# Style of the summary boxes
CARD_STYLE = {
    "flex": 1,
    "border": "1px solid #dddddd",
    "borderRadius": "8px",
    "padding": "12px 16px",
    "backgroundColor": "#faf8f5"
}


# Style of the ranking buttons
def ranking_button_style(selected):

    return {
        "backgroundColor": "#7950F2" if selected else "#F0F1F3",
        "color": "#FFFFFF" if selected else "#495057",
        "border": "none",
        "borderRadius": "8px",
        "padding": "8px 12px",
        "fontSize": "14px",
        "fontFamily": "Arial, sans-serif",
        "fontWeight": "500",
        "cursor": "pointer",
        "whiteSpace": "nowrap"
    }


# Turn calendar date into YYYY-MM
def month_from_date(selected_date):
    if not selected_date:
        return "All"
    return selected_date[:7]


# Month number -> month name
def format_month(month):
    return month_name[int(month[-2:])]


# Build one summary box
def make_card(title, value, note, value_color="#000000"):

    return html.Div([

        html.Div(
            title,
            style={
                "fontSize": "13px",
                "color": "#555555"
            }
        ),

        html.Div(
            value,
            style={
                "fontSize": "28px",
                "fontWeight": "bold",
                "margin": "4px 0",
                "color": value_color
            }
        ),

        html.Div(
            note,
            style={
                "fontSize": "13px",
                "color": "#555555"
            }
        )

    ], style=CARD_STYLE)


# Initialize Dash
app = Dash(__name__)
server = app.server


# Dashboard layout
app.layout = dmc.MantineProvider(html.Div([

    # Dashboard title
    html.H1(
        "2025 Supermarket Sales & Market Basket Analysis",
        style={"fontSize": "28px"}
    ),

    # Global month filter
    html.Label("Select a month: "),

    dmc.MonthPickerInput(
        id="date-picker",
        value=None,
        valueFormat="MMMM",
        minDate="2025-01-01",
        maxDate="2025-12-31",
        defaultDate="2025-01-01",
        placeholder="All months",
        clearable=True,
        w=250
    ),

    html.Span(
        "  Pick a month, or clear it to see all months.",
        style={
            "fontSize": "13px",
            "color": "#666666"
        }
    ),

    html.Br(),
    html.Br(),

    # Summary boxes
    html.Div(
        id="summary-section",
        style={
            "display": "flex",
            "gap": "12px"
        }
    ),

    html.Br(),

    # Main dashboard
    html.Div([

        # Left column: Product Revenue
        html.Div([

            # Revenue chart title
            html.H3(
                id="revenue-section-title",
                style={
                    "fontSize": "18px",
                    "fontWeight": "600",
                    "margin": "15px 15px 12px 15px"
                }
            ),

            # Store selected product ranking
            dcc.Store(
                id="ranking-store",
                data="Bottom 5"
            ),

            # Product Ranking Filter
            html.Div([

                html.Div([

                    html.Button(
                        "Top 5 Products",
                        id="top-5-button",
                        n_clicks=0,
                        style=ranking_button_style(False)
                    ),

                    html.Button(
                        "Bottom 5 Products",
                        id="bottom-5-button",
                        n_clicks=0,
                        style=ranking_button_style(True)
                    )

                ], style={
                    "display": "inline-flex",
                    "backgroundColor": "#F0F1F3",
                    "borderRadius": "10px",
                    "padding": "3px",
                    "gap": "3px"
                })

            ], style={
                "padding": "0px 15px 5px 15px"
            }),

            # Revenue chart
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

                dcc.Graph(
                    id="heatmap-chart"
                )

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
                        options=[
                            {"label": d, "value": d}
                            for d in DAY_TYPES
                        ],
                        value="All days",
                        clearable=False,
                        style={
                            "width": "140px",
                            "fontSize": "13px"
                        }
                    )

                ], style={
                    "padding": "10px 10px 0 10px"
                }),

                dcc.Graph(
                    id="hour-chart"
                )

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
}))


# Update the three summary boxes
@app.callback(
    Output("summary-section", "children"),
    Input("date-picker", "value")
)
def update_summary(selected_date):

    selected_month = month_from_date(selected_date)

    # Box 1: Total revenue
    if selected_month == "All":

        total = monthly_revenue.sum()
        period = "2025"

    else:

        total = monthly_revenue.get(selected_month, 0)
        period = format_month(selected_month)


    # Box 2: Best month or revenue comparison
    if selected_month == "All":

        best_month = monthly_revenue.idxmax()

        box2 = make_card(
            "Best Month",
            format_month(best_month),
            f"£{monthly_revenue.max():,.2f} revenue"
        )

    else:

        previous = f"2025-{int(selected_month[-2:]) - 1:02d}"

        if (
            previous in monthly_revenue.index
            and monthly_revenue[previous] > 0
        ):

            change = (
                (total - monthly_revenue[previous])
                / monthly_revenue[previous]
            ) * 100

            arrow = "▲" if change >= 0 else "▼"
            color = "#2e7d32" if change >= 0 else "#c62828"

            box2 = make_card(
                "Revenue vs Previous Month",
                f"{arrow} {abs(change):.1f}%",
                f"{format_month(previous)}: £{monthly_revenue[previous]:,.2f}",
                color
            )

        else:

            box2 = make_card(
                "Revenue vs Previous Month",
                "No comparison",
                "January is the first month in the data"
            )


    # Box 3: Quietest hour (best time for a promotion)
    hour_summary, hour_average = get_hour_summary(
        hourly_df,
        selected_month,
        "All days",
        "revenue"
    )

    quietest = hour_summary.loc[
        hour_summary["revenue"].idxmin()
    ]

    hour = int(quietest["hour"])

    if hour_average > 0:

        below = (
            (hour_average - quietest["revenue"])
            / hour_average
        ) * 100

        quiet_note = (
            f"£{quietest['revenue']:,.2f} revenue · "
            f"{below:.0f}% below the hourly average ({period})"
        )

    else:

        quiet_note = f"No sales data ({period})"

    box3 = make_card(
        "Quietest Hour (best time for a promotion)",
        f"{hour:02d}:00 – {hour:02d}:59",
        quiet_note
    )


    return [

        make_card(
            "Total Revenue",
            f"£{total:,.2f}",
            period
        ),

        box2,

        box3

    ]


# Update product ranking and button colors
@app.callback(
    Output("ranking-store", "data"),
    Output("top-5-button", "style"),
    Output("bottom-5-button", "style"),
    Input("top-5-button", "n_clicks"),
    Input("bottom-5-button", "n_clicks")
)
def update_ranking(top_clicks, bottom_clicks):

    if ctx.triggered_id == "top-5-button":

        ranking = "Top 5"

    else:

        ranking = "Bottom 5"

    return (
        ranking,
        ranking_button_style(ranking == "Top 5"),
        ranking_button_style(ranking == "Bottom 5")
    )


# Update revenue chart
@app.callback(
    Output("revenue-chart", "figure"),
    Output("revenue-section-title", "children"),
    Input("date-picker", "value"),
    Input("ranking-store", "data"),
    Input("revenue-chart", "hoverData")
)
def update_revenue(selected_date, ranking, hover_data):

    selected_month = month_from_date(selected_date)

    # Update title according to selected month
    if selected_month == "All":
        period = "All Months"

    else:
        period = format_month(selected_month)

    title = f"{ranking} Products by Revenue ({period})"

    # Create revenue figure
    fig = create_revenue_figure(
        selected_month,
        ranking=ranking,
        hover_data=hover_data
    )

    fig.update_layout(
        height=662,
        title=None,
        margin={
            "l": 20,
            "r": 180,
            "t": 20,
            "b": 100
        },
        yaxis_title=None,
        bargap=0.25
    )

    fig.update_yaxes(
        tickfont={"size": 11},
        automargin=True
    )

    return fig, title


# Update heatmap
@app.callback(
    Output("heatmap-chart", "figure"),
    Input("date-picker", "value")
)
def update_dashboard(selected_date):

    selected_month = month_from_date(selected_date)

    heatmap_fig = create_heatmap_figure(selected_month)

    # Market Basket Heatmap
    heatmap_fig.update_layout(
        height=470,
        margin={
            "l": 20,
            "r": 30,
            "t": 70,
            "b": 20
        },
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
        colorbar={
            "thickness": 12,
            "len": 0.85
        },
        selector={"type": "heatmap"}
    )

    return heatmap_fig


# Update promotion timing chart
@app.callback(
    Output("hour-chart", "figure"),
    Input("date-picker", "value"),
    Input("hour-day-filter", "value")
)
def update_hour_chart(selected_date, day_type):

    selected_month = month_from_date(selected_date)

    hour_fig = create_hour_figure(
        selected_month,
        day_type
    )

    hour_fig.update_layout(
        height=300,
        margin={
            "l": 60,
            "r": 20,
            "t": 80,
            "b": 50
        },
        title_font_size=14
    )

    return hour_fig


# Run application
if __name__ == "__main__":
    app.run(debug=True, dev_tools_ui=False)