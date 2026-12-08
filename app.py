
import sqlite3
from calendar import month_name
import dash_mantine_components as dmc
from dash import Dash, html, dcc, dash_table, Input, Output

from prototypes.tina_revenue import get_revenue_data, DB_PATH
from prototypes.ning_customers import get_spend_data
from prototypes.tina_revenue_dash import create_revenue_figure
from prototypes.amelia_heatmap_dash import create_heatmap_figure
from prototypes.ning_customers_dash import (
    create_customer_figure,
    create_customer_table
)


# Data for the summary boxes
revenue_df = get_revenue_data()
spend_df = get_spend_data()

with sqlite3.connect(DB_PATH) as conn:
    registered_customers = conn.execute(
        "SELECT COUNT(*) FROM Customer"
    ).fetchone()[0]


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
            style={"fontSize": "13px", "color": "#555555"}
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
            style={"fontSize": "13px", "color": "#555555"}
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
        style={"fontSize": "13px", "color": "#666666"}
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

            # Product Ranking Filter
            html.Div([

                html.Label(
                    "Product Ranking",
                    style={
                        "fontWeight": "bold",
                        "fontSize": "14px"
                    }
                ),

                dcc.Dropdown(
                    id="ranking-dropdown",
                    options=[
                        {
                            "label": "Top 5 Products",
                            "value": "Top 5"
                        },
                        {
                            "label": "Bottom 5 Products",
                            "value": "Bottom 5"
                        }
                    ],
                    value="Top 5",
                    clearable=False,
                    style={"width": "250px"}
                )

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

            # Customer Spending Distribution
            html.Div([

                dcc.Graph(
                    id="spend-chart"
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
    }),

    # Customer details table
    html.Br(),

    html.H4(
        id="spend-table-title"
    ),

    dash_table.DataTable(
        id="spend-table",

        columns=[
            {
                "name": "Customer ID",
                "id": "customer_id"
            },
            {
                "name": "Total Spend (£)",
                "id": "total_spend"
            }
        ],

        page_size=10,
        sort_action="native",

        style_cell={
            "textAlign": "left",
            "padding": "6px"
        },

        style_header={
            "fontWeight": "bold"
        }
    )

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


    # Box 3: Customers who made a purchase
    if selected_month == "All":

        buyers = spend_df["customer_id"].nunique()

    else:

        buyers = spend_df[
            spend_df["month"] == selected_month
        ]["customer_id"].nunique()


    return [

        make_card(
            "Total Revenue",
            f"£{total:,.2f}",
            period
        ),

        box2,

        make_card(
            "Customers Who Purchased",
            f"{buyers:,}",
            f"out of {registered_customers:,} registered customers ({period})"
        )

    ]


# Update revenue chart
@app.callback(
    Output("revenue-chart", "figure"),
    Output("revenue-section-title", "children"),
    Input("date-picker", "value"),
    Input("ranking-dropdown", "value"),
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


# Update heatmap and customer spending chart
@app.callback(
    Output("heatmap-chart", "figure"),
    Output("spend-chart", "figure"),
    Input("date-picker", "value")
)
def update_dashboard(selected_date):

    selected_month = month_from_date(selected_date)

    heatmap_fig = create_heatmap_figure(selected_month)
    customer_fig = create_customer_figure(selected_month)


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


    # Customer Spending Distribution
    customer_fig.update_layout(
        height=270,
        margin={
            "l": 60,
            "r": 20,
            "t": 80,
            "b": 50
        },
        title_font_size=16
    )

    return heatmap_fig, customer_fig


# Update customer details table
@app.callback(
    Output("spend-table", "data"),
    Output("spend-table-title", "children"),
    Input("spend-chart", "clickData"),
    Input("date-picker", "value")
)
def update_table(click_data, selected_date):

    selected_month = month_from_date(selected_date)

    return create_customer_table(
        click_data,
        selected_month
    )


# Run application
if __name__ == "__main__":
    app.run(debug=True)