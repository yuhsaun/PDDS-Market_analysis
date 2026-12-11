from dash import Dash, html, dcc, Input, Output
import dash_mantine_components as dmc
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
app.layout = dmc.MantineProvider(html.Div([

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

    html.Br(),

    html.Label("Product Ranking"),

    dmc.SegmentedControl(
        id="ranking-dropdown",
        data=[
            {"label": "Top 5 Products", "value": "Top 5"},
            {"label": "Bottom 5 Products", "value": "Bottom 5"}
        ],
        value="Bottom 5",
        color="violet",
        size="sm",
        radius="md",
        styles={
            "root": {
                "backgroundColor": "#F0F1F3"
            },
            "indicator": {
                "backgroundColor": "#7950F2"
            },
            "label": {
                "fontWeight": 500
            }
        }
    ),

    html.Br(),

    dcc.Graph(
        id="revenue-chart",
        clear_on_unhover=True
    )

]))


# Create revenue figure
def create_revenue_figure(
    selected_month,
    ranking="Bottom 5",
    hover_data=None
):

    # Filter by selected month
    if selected_month == "All":

        filtered_df = (
            df.groupby(
                ["product_id", "product_name"],
                as_index=False
            )["total_revenue"].sum()
        )

        period = "All Months"

    else:

        filtered_df = df[
            df["month"] == selected_month
        ].copy()

        period = format_month(selected_month)


    # Calculate average revenue across all products
    average_revenue = filtered_df["total_revenue"].mean()


    # Select Top 5 or Bottom 5
    if ranking == "Top 5":

        chart_df = filtered_df.nlargest(
            5, "total_revenue"
        )

    else:

        chart_df = filtered_df.nsmallest(
            5, "total_revenue"
        )


    # Sort products
    chart_df = chart_df.sort_values(
        "total_revenue",
        ascending=True
    ).copy()


    # Calculate percentage difference from average
    def get_percentage_label(revenue):

        if average_revenue == 0:
            return "N/A"

        difference = (
            (revenue - average_revenue)
            / average_revenue
        ) * 100

        if difference < 0:
            return f"{abs(difference):.0f}% below avg."

        elif difference > 0:
            return f"{difference:.0f}% above avg."

        return "At average"


    # Bar labels
    chart_df["bar_label"] = chart_df["total_revenue"].apply(
        lambda x: f"£{x:,.2f} ({get_percentage_label(x)})"
    )


    # Create horizontal bar chart
    fig = px.bar(
        chart_df,
        x="total_revenue",
        y="product_name",
        orientation="h",
        text="bar_label",

        color="total_revenue",
        color_continuous_scale=[
            "#E6DDF0",
            "#C7B5DA",
            "#A18ABB",
            "#8064A2",
            "#4B356A"
        ],

        range_color=[
            filtered_df["total_revenue"].min(),
            filtered_df["total_revenue"].max()
        ],

        title=f"{ranking} Products by Revenue ({period})",

        labels={
            "total_revenue": "Total Revenue (£)",
            "product_name": "Product Name"
        }
    )


    # Hover highlight
    if hover_data and hover_data.get("points"):

        hovered_product = hover_data["points"][0]["y"]

        if hovered_product in chart_df["product_name"].values:

            opacity = [
                1 if product == hovered_product else 0.2
                for product in chart_df["product_name"]
            ]

        else:

            opacity = [1] * len(chart_df)

    else:

        opacity = [1] * len(chart_df)


    fig.update_traces(
        marker_opacity=opacity,
        textposition="outside",
        cliponaxis=False,

        hovertemplate=(
            "<b>%{y}</b><br>"
            "Total Revenue: £%{x:,.2f}"
            "<extra></extra>"
        )
    )


    # Chart layout
    fig.update_layout(
        template="plotly_white",
        height=550,
        showlegend=False,
        coloraxis_showscale=False,

        margin=dict(
            l=20,
            r=180,
            t=75,
            b=100
        ),

        xaxis_title="Total Revenue (£)",
        yaxis_title=None,

        yaxis={
            "categoryorder": "total ascending"
        },

        font=dict(
            family="Arial",
            color="#333333"
        )
    )


    # Average reference line
    fig.add_vline(
        x=average_revenue,
        line_dash="dash",
        line_color="#00796B",
        line_width=3.5,

        annotation_text=(
            f"Average: £{average_revenue:,.2f}"
        ),

        annotation_position="top",

        annotation_font=dict(
            size=14,
            color="#00796B",
            family="Arial"
        )
    )


    # Currency note
    fig.add_annotation(
        text="Note: All revenue values are reported in British pounds (£).",
        xref="paper",
        yref="paper",
        x=0,
        y=-0.22,
        showarrow=False,
        font=dict(
            size=12,
            color="#666666"
        ),
        xanchor="left"
    )

    return fig


# Update chart
@app.callback(
    Output("revenue-chart", "figure"),
    Input("month-dropdown", "value"),
    Input("ranking-dropdown", "value"),
    Input("revenue-chart", "hoverData")
)
def update_chart(selected_month, ranking, hover_data):

    return create_revenue_figure(
        selected_month,
        ranking,
        hover_data
    )


# Run application
if __name__ == "__main__":
    app.run(debug=True)