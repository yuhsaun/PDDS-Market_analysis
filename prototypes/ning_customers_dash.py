from calendar import month_name
from dash import Dash, html, dcc, dash_table, Input, Output
import plotly.express as px
from prototypes.ning_customers import (
    get_spend_data,
    get_customer_spend,
    get_spend_range_summary,
    SPEND_RANGES,
)

# Load data
df = get_spend_data()

# Convert YYYY-MM to month name
def format_month(month):
    return month_name[int(month[-2:])]


# Available months ("All" = whole year)
months = ["All"] + sorted(df["month"].unique())

# Colors for the spend ranges (light = low spend, dark = high spend)
COLORS = ["#a9d6e5", "#61a5c2", "#2c7da0", "#013a63"]
RANGE_COLORS = dict(zip(SPEND_RANGES, COLORS))

NOTE_STYLE = {
    "backgroundColor": "#f5f7fa",
    "borderLeft": "4px solid #2c7da0",
    "padding": "10px 14px",
    "margin": "10px 0",
    "fontSize": "14px",
}

# Initialize Dash
app = Dash(__name__)

# Dashboard layout
app.layout = html.Div([
    html.H2("How Many Customers Fall into Each Spend Range?"),

    # Explanatory note
    html.Div([
        html.P(
            "Each customer's purchases are added up to get their total spend, "
            "then the customer is placed into one spend range. "
            "This shows whether most customers are low, medium or high spenders.",
            style={"margin": "0 0 6px 0"}
        ),
        html.P(
            "How to use: choose a month, switch between number and % of customers, "
            "hover over a bar for details, and click a bar to list its customers below.",
            style={"margin": "0"}
        ),
    ], style=NOTE_STYLE),

    html.Label("Select Month"),

    dcc.Dropdown(
        id="spend-month-dropdown",
        options=[
            {"label": "All months" if month == "All" else format_month(month),
             "value": month}
            for month in months
        ],
        value="All",
        clearable=False
    ),

    html.Br(),

    html.Label("Show as"),

    dcc.RadioItems(
        id="spend-mode",
        options=[
            {"label": " Number of customers", "value": "customers"},
            {"label": " % of customers", "value": "percent"},
        ],
        value="customers",
        inline=True
    ),

        html.P(
        "Tip: click any bar to see the list of customers in that range.",
        style={"fontWeight": "bold", "color": "#2c7da0", "margin": "12px 0 0 0"}
    ),

    dcc.Graph(id="spend-chart"),

    html.P(
        "Note: each range includes its lower amount "
        "(e.g. a customer who spent exactly £100 is in \"£100 - $200\").",
        style={"fontSize": "12px", "color": "#666"}
    ),

    html.H4(id="spend-table-title"),

    dash_table.DataTable(
        id="spend-table",
        columns=[
            {"name": "Customer ID", "id": "customer_id"},
            {"name": "Total Spend (£)", "id": "total_spend"},
        ],
        page_size=10,
        sort_action="native",
        style_cell={"textAlign": "left", "padding": "6px"},
        style_header={"fontWeight": "bold"}
    )
])


# Create customer spending figure
def create_customer_figure(selected_month, mode="customers"):

    # Total spend per customer for the selected month
    customers = get_customer_spend(df, selected_month)
    summary = get_spend_range_summary(customers)

    month_text = "All Months" if selected_month == "All" else format_month(selected_month)
    y_label = "% of Customers" if mode == "percent" else "Number of Customers"

    # Create bar chart
    fig = px.bar(
        summary,
        x="spend_range",
        y=mode,
        color="spend_range",
        color_discrete_map=RANGE_COLORS,
        text_auto=".1f" if mode == "percent" else True,
        custom_data=["customers", "percent", "avg_spend"],
        title=f"Customers by Total Spend ({month_text}) - "
              f"{len(customers):,} customers"
              "<br><sup>Click a bar to see its customers in the table below</sup>",
        labels={
            "spend_range": "Total Spend per Customer",
            mode: y_label
        }
    )

    # Hover information
    fig.update_traces(
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Customers: %{customdata[0]:,}<br>"
            "Share: %{customdata[1]:.1f}%<br>"
            "Average spend: £%{customdata[2]:,.2f}"
            "<extra></extra>"
        )
    )

    # Keep ranges in low -> high order
    fig.update_layout(
        xaxis={"categoryorder": "array", "categoryarray": SPEND_RANGES},
        template="plotly_white",
        showlegend=False,
        height=550
    )

    return fig


# Create customer details table
def create_customer_table(click_data, selected_month):

    if click_data is None:
        return [], "Click a bar to see its customers"

    selected_range = click_data["points"][0]["x"]

    customers = get_customer_spend(df, selected_month)
    customers = customers[customers["spend_range"] == selected_range]
    customers = customers.astype({"customer_id": str})

    title = f"Customers in '{selected_range}' ({len(customers):,})"
    return customers[["customer_id", "total_spend"]].to_dict("records"), title


# Update chart when the month or display mode changes
@app.callback(
    Output("spend-chart", "figure"),
    Input("spend-month-dropdown", "value"),
    Input("spend-mode", "value")
)
def update_chart(selected_month, mode):
    return create_customer_figure(selected_month, mode)


# Show customers of the clicked bar
@app.callback(
    Output("spend-table", "data"),
    Output("spend-table-title", "children"),
    Input("spend-chart", "clickData"),
    Input("spend-month-dropdown", "value")
)
def update_table(click_data, selected_month):
    return create_customer_table(click_data, selected_month)


# Run application
if __name__ == "__main__":
    app.run(debug=True)