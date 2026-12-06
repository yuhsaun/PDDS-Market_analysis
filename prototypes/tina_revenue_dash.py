
from dash import Dash, html, dcc, Input, Output
import plotly.express as px
from datetime import datetime
from prototypes.tina_revenue import get_revenue_data

# Load data
df = get_revenue_data()
months = sorted(df["month"].unique())


# Convert YYYY-MM to month name
def format_month(month):
    return datetime.strptime(month, "%Y-%m").strftime("%B")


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
            {"label": format_month(month), "value": month}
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
    if selected_month == "All":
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

        period = format_month(selected_month)


    # Select top 5 products
    filtered_df = filtered_df.nlargest(
        5, "total_revenue"
    )


    # Create horizontal bar chart
    fig = px.bar(
        filtered_df,
        x="total_revenue",
        y="product_name",
        orientation="h",
        text_auto=".2f",
        color="total_revenue",

        # Green gradient color scale
        color_continuous_scale=[
            "#D9F0E1",
            "#91C9A5",
            "#4D9B6B",
            "#164B35"
        ],

        title=f"Top 5 Products by Revenue ({period})",

        labels={
            "total_revenue": "Total Revenue (NTD)",
            "product_name": "Product Name"
        }
    )


    # Highlight hovered product
    if hover_data and hover_data.get("points"):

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
        height=500,

        # Leave space for currency note
        margin=dict(
            l=20,
            r=30,
            t=70,
            b=100
        )
    )


    # Currency note below chart
    fig.add_annotation(
        text="Note: All revenue values are reported in New Taiwan Dollars (NTD).",
        xref="paper",
        yref="paper",
        x=0,
        y=-0.23,
        showarrow=False,
        font=dict(
            size=12,
            color="#666666"
        ),
        xanchor="left"
    )


    # Hover information
    fig.update_traces(
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Total Revenue: NTD %{x:,.2f}"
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
