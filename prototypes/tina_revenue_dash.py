from dash import Dash, html, dcc, Input, Output
import plotly.express as px
from tina_revenue import get_revenue_data

# Load data
df = get_revenue_data()

# Available months
months = sorted(df["month"].unique())

# Initialize Dash
app = Dash(__name__)

# Dashboard layout
app.layout = html.Div([
    html.H2("2025 Monthly Product Revenue"),

    html.Label("Select Month"),

    dcc.Dropdown(
        id="month-dropdown",
        options=[
            {"label": month, "value": month}
            for month in months
        ],
        value=months[0],
        clearable=False
    ),

    dcc.Graph(id="revenue-chart")
])


# Update chart when the selected month changes
@app.callback(
    Output("revenue-chart", "figure"),
    Input("month-dropdown", "value")
)
def update_chart(selected_month):

    # Filter data by month
    filtered_df = df[df["month"] == selected_month]

    # Select top 10 products
    filtered_df = filtered_df.nlargest(
        10, "total_revenue"
    )

    # Create horizontal bar chart
    fig = px.bar(
        filtered_df,
        x="total_revenue",
        y="product_name",
        orientation="h",
        text_auto=".2f",
        title=f"Top 10 Products by Revenue ({selected_month})",
        labels={
            "total_revenue": "Total Revenue",
            "product_name": "Product Name"
        }
    )

    # Sort products from highest to lowest
    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        template="plotly_white",
        height=550
    )

    return fig


# Run application
if __name__ == "__main__":
    app.run(debug=True)