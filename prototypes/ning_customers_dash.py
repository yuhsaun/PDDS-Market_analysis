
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

# Available months ("All" = whole year)
months = ["All"] + sorted(df["month"].unique())

# Colors for the three spend ranges
RANGE_COLORS = {
    "Under $50": "#8ecae6",
    "$50 - $100": "#219ebc",
    "Over $100": "#023047",
}

# Initialize Dash
app = Dash(__name__)

# Dashboard layout
app.layout = html.Div([
    html.H2("How Many Customers Fall into Each Spend Range?"),

    html.Label("Select Month"),

    dcc.Dropdown(
        id="spend-month-dropdown",
        options=[
            {"label": "All months" if month == "All" else month, "value": month}
            for month in months
        ],
        value="All",
        clearable=False
    ),

    html.Br(),

    dcc.Graph(id="spend-chart"),

    html.H4(id="spend-table-title"),

    dash_table.DataTable(
        id="spend-table",
        columns=[
            {"name": "Customer ID", "id": "customer_id"},
            {"name": "Total Spend ($)", "id": "total_spend"},
        ],
        page_size=10,
        sort_action="native",
        style_cell={"textAlign": "left", "padding": "6px"},
        style_header={"fontWeight": "bold"}
    )
])


# Create customer spending figure
def create_customer_figure(selected_month):

    # Total spend per customer for the selected month
    customers = get_customer_spend(df, selected_month)
    summary = get_spend_range_summary(customers)

    month_text = "All Months" if selected_month == "All" else selected_month

    # Create bar chart
    fig = px.bar(
        summary,
        x="spend_range",
        y="customers",
        color="spend_range",
        color_discrete_map=RANGE_COLORS,
        text_auto=True,
        custom_data=["customers", "percent", "avg_spend"],
        title=f"Customers by Total Spend ({month_text}) - "
              f"{len(customers):,} customers",
        labels={
            "spend_range": "Total Spend per Customer",
            "customers": "Number of Customers"
        }
    )

    # Hover information
    fig.update_traces(
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Customers: %{customdata[0]:,}<br>"
            "Share: %{customdata[1]:.1f}%<br>"
            "Average spend: $%{customdata[2]:,.2f}"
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


# Update chart when the selected month changes
@app.callback(
    Output("spend-chart", "figure"),
    Input("spend-month-dropdown", "value")
)
def update_chart(selected_month):
    return create_customer_figure(selected_month)


# Update table when a bar is clicked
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