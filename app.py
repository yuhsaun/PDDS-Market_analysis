
from dash import Dash, html, dcc, dash_table, Input, Output

from prototypes.tina_revenue_dash import create_revenue_figure
from prototypes.amelia_heatmap_dash import create_heatmap_figure
from prototypes.ning_customers_dash import (
    create_customer_figure,
    create_customer_table
)

# Initialize Dash
app = Dash(__name__)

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

            # Customer Spending Distribution
            html.Div([

                dcc.Graph(id="spend-chart")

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

    html.H4(id="spend-table-title"),

    dash_table.DataTable(
        id="spend-table",
        columns=[
            {"name": "Customer ID", "id": "customer_id"},
            {"name": "Total Spend ($)", "id": "total_spend"}
        ],
        page_size=10,
        sort_action="native",
        style_cell={
            "textAlign": "left",
            "padding": "6px"
        },
        style_header={"fontWeight": "bold"}
    )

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


# Update heatmap and customer spending chart
@app.callback(
    Output("heatmap-chart", "figure"),
    Output("spend-chart", "figure"),
    Input("month-dropdown", "value")
)
def update_dashboard(selected_month):

    heatmap_fig = create_heatmap_figure(selected_month)
    customer_fig = create_customer_figure(selected_month)

    # -----------------------------
    # Market Basket Heatmap
    # -----------------------------

    heatmap_fig.update_layout(
        height=400,
        margin={"l": 20, "r": 30, "t": 50, "b": 20},
        title_font_size=16
    )

    # Shorten product names on the Y-axis
    if len(heatmap_fig.data) > 0:

        product_names = list(heatmap_fig.data[0].y)

        short_names = [
            name[:18] + "..." if len(name) > 18 else name
            for name in product_names
        ]

        heatmap_fig.update_yaxes(
            tickmode="array",
            tickvals=product_names,
            ticktext=short_names,
            tickfont={"size": 10},
            automargin=True,
            showgrid=False
        )

    # Hide X-axis product names
    heatmap_fig.update_xaxes(
        showticklabels=False,
        showgrid=False
    )

    # Adjust colorbar and hover information
    heatmap_fig.update_traces(
        colorbar={
            "title": "Frequency",
            "thickness": 12,
            "len": 0.85
        },
        hovertemplate=(
            "<b>%{y}</b><br>"
            "<b>%{x}</b><br>"
            "Bought together: %{z} times"
            "<extra></extra>"
        ),
        selector={"type": "heatmap"}
    )

    # -----------------------------
    # Customer Spending Distribution
    # -----------------------------

    customer_fig.update_layout(
        height=250,
        margin={"l": 60, "r": 20, "t": 60, "b": 50},
        title_font_size=16
    )

    return heatmap_fig, customer_fig


# Update customer details table
@app.callback(
    Output("spend-table", "data"),
    Output("spend-table-title", "children"),
    Input("spend-chart", "clickData"),
    Input("month-dropdown", "value")
)
def update_table(click_data, selected_month):

    return create_customer_table(click_data, selected_month)


# Run application
if __name__ == "__main__":
    app.run(debug=True)