from dash import Dash, html, dcc, Input, Output
import plotly.express as px
from prototypes.tina_revenue import get_revenue_data

# Load data
df = get_revenue_data()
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
            {"label": "All Months", "value": "All"}
        ] + [
            {"label": month, "value": month}
            for month in months
        ],
        value="All",
        clearable=False
    ),

    dcc.Graph(
        id="revenue-chart",
        clear_on_unhover=True
    )
])


# Create revenue figure
def create_revenue_figure(selected_month, hover_data=None):

    # Filter by selected month
    if selected_month.lower() == "all":
        filtered_df = (
            df.groupby(
                ["product_id", "product_name"],
                as_index=False
            )["total_revenue"].sum()
        )
        period = "All Months - 2025"

    else:
        filtered_df = df[
            df["month"] == selected_month
        ].copy()

        period = selected_month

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
        color="total_revenue",
        color_continuous_scale=[
            "#C6DBEF",
            "#6BAED6",
            "#2171B5",
            "#08306B"
        ],
        title=f"Top 10 Products by Revenue ({period})",
        labels={
            "total_revenue": "Total Revenue",
            "product_name": "Product Name"
        }
    )

    # Highlight hovered product
    if hover_data:
        hovered_product = hover_data["points"][0]["y"]

        opacity = [
            1 if product == hovered_product else 0.2
            for product in filtered_df["product_name"]
        ]

        fig.update_traces(marker_opacity=opacity)

    else:
        fig.update_traces(marker_opacity=1)

    # Chart layout
    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        template="plotly_white",
        coloraxis_showscale=False,
        height=550
    )

    # Hover information
    fig.update_traces(
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Total Revenue: %{x:,.2f}"
            "<extra></extra>"
        )
    )

    return fig


# Update chart
@app.callback(
    Output("revenue-chart", "figure"),
    Input("month-dropdown", "value"),
    Input("revenue-chart", "hoverData")
)
def update_chart(selected_month, hover_data):
    return create_revenue_figure(selected_month, hover_data)


# Run application
if __name__ == "__main__":
    app.run(debug=True)
