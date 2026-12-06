
from dash import Dash, html, dcc, Input, Output
from calendar import month_name
import numpy as np
import plotly.graph_objects as go
from prototypes.amelia_heatmap import get_pair_data, get_pairs, get_pair_matrix

# Short names used ONLY as axis labels so they fit in the dashboard.
# The hover pop-up always shows the full product name from the database.
SHORT_NAMES = {
    "WHITE HANGING HEART T-LIGHT HOLDER": "White Heart T-Light",
    "WHITE METAL LANTERN": "White Metal Lantern",
    "CREAM CUPID HEARTS COAT HANGER": "Cream Cupid Coat Hanger",
    "ASSORTED COLOUR BIRD ORNAMENT": "Assorted Bird Ornament",
    "POPPY'S PLAYHOUSE BEDROOM": "Poppy's Bedroom",
    "POPPY'S PLAYHOUSE KITCHEN": "Poppy's Kitchen",
    "ALARM CLOCK BAKELIKE PINK": "Alarm Clock Pink",
    "ALARM CLOCK BAKELIKE RED": "Alarm Clock Red",
    "ALARM CLOCK BAKELIKE GREEN": "Alarm Clock Green",
    "HOT WATER BOTTLE TEA AND SYMPATHY": "Hot Water Bottle",
    "RED HANGING HEART T-LIGHT HOLDER": "Red Heart T-Light",
    "JUMBO BAG PINK POLKADOT": "Jumbo Bag Pink Polkadot",
    "JUMBO  BAG BAROQUE BLACK WHITE": "Jumbo Bag Baroque",
    "JUMBO BAG CHARLIE AND LOLA TOYS": "Jumbo Bag Charlie & Lola",
    "RETROSPOT TEA SET CERAMIC 11 PC": "Retrospot Tea Set",
    "GIRLY PINK TOOL SET": "Girly Pink Tool Set",
    "JUMBO SHOPPER VINTAGE RED PAISLEY": "Jumbo Shopper Paisley",
    "INFLATABLE POLITICAL GLOBE": "Inflatable Globe",
    "VINTAGE SNAKES & LADDERS": "Snakes & Ladders",
    "CHOCOLATE CALCULATOR": "Chocolate Calculator",
    "WOOD BLACK BOARD ANT WHITE FINISH": "Wood Black Board",
    "COLOUR GLASS T-LIGHT HOLDER HANGING": "Colour Glass T-Light",
    "HANGING METAL HEART LANTERN": "Metal Heart Lantern",
    "SET 3 WICKER OVAL BASKETS W LIDS": "Set 3 Wicker Baskets",
    "JAM MAKING SET PRINTED": "Jam Set Printed",
    "JAM MAKING SET WITH JARS": "Jam Set With Jars",
    "WHITE WIRE EGG HOLDER": "White Wire Egg Holder",
    "JUMBO BAG RED RETROSPOT": "Jumbo Bag Red Retrospot",
}

# Light to dark purples; darker = bought together more often
PURPLES = ["#efedf5", "#cbc9e2", "#9e9ac8", "#6a51a3", "#3f007d"]


# Split the counts into up to 5 steps based on this month's maximum.
# Returns the step edges (whole numbers), the colorscale and the legend labels.
def make_color_steps(max_value):
    n = int(min(5, max_value))
    edges = [int(np.ceil(max_value * i / n)) for i in range(n + 1)]
    colors = [PURPLES[i] for i in np.linspace(0, 4, n).round().astype(int)]

    # A step covers whole numbers edges[i]+1 ... edges[i+1]
    # (the 0.5 keeps whole numbers away from the step borders)
    colorscale = []
    tickvals, ticktext = [], []
    for i in range(n):
        start = 0 if i == 0 else (edges[i] + 0.5) / max_value
        end = 1 if i == n - 1 else (edges[i + 1] + 0.5) / max_value
        colorscale += [[start, colors[i]], [end, colors[i]]]

        low, high = edges[i] + 1, edges[i + 1]
        ticktext.append(str(low) if low == high else f"{low}-{high}")
        tickvals.append((edges[i] + 0.5 + min(edges[i + 1] + 0.5, max_value)) / 2)

    return colorscale, tickvals, ticktext

# Load data
df = get_pair_data()

# Available months ("All" = whole year)
months = ["All"] + sorted(df["month"].unique())

# Initialize Dash
app = Dash(__name__)

# Dashboard layout
app.layout = html.Div([
    html.H2("Which Products Are Bought Together?"),

    html.Label("Select Month"),

    dcc.Dropdown(
        id="pairs-month-dropdown",
        options=[
            {"label": "All months" if month == "All" else month, "value": month}
            for month in months
        ],
        value="All",
        clearable=False
    ),

    dcc.Graph(id="pairs-heatmap")
])


# Create heatmap figure
def create_heatmap_figure(selected_month):

    # Month name only (the dashboard title already says 2025)
    month_text = (
        "All Months" if selected_month == "All"
        else month_name[int(selected_month[-2:])]
    )
    matrix = get_pair_matrix(get_pairs(df, selected_month))

    # No pairs in this month
    if matrix.empty:
        fig = go.Figure()
        fig.add_annotation(
            text=f"No transactions with 2+ products in {month_text}",
            showarrow=False,
            font={"size": 16}
        )
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False)
        fig.update_layout(
            template="plotly_white",
            height=550
        )
        return fig

    # Short names for the axes, full names for the hover pop-up
    short_x = [SHORT_NAMES.get(name, name.title()) for name in matrix.columns]
    short_y = [SHORT_NAMES.get(name, name.title()) for name in matrix.index]
    hover_names = [[[row, col] for col in matrix.columns] for row in matrix.index]

    max_value = int(np.nanmax(matrix.values))
    colorscale, tickvals, ticktext = make_color_steps(max_value)

    # Create heatmap
    fig = go.Figure(go.Heatmap(
        z=matrix.values,
        x=short_x,
        y=short_y,
        customdata=hover_names,
        zmin=0,
        zmax=max_value,
        colorscale=colorscale,
        hoverongaps=False,
        xgap=1,
        ygap=1,
        colorbar={
            "title": "Transactions<br>with both<br>products",
            "tickmode": "array",
            "tickvals": tickvals,
            "ticktext": ticktext
        },
        hovertemplate=(
            "<b>Product 1:</b> %{customdata[0]}<br>"
            "<b>Product 2:</b> %{customdata[1]}<br>"
            "Bought together in <b>%{z}</b> transactions"
            "<extra></extra>"
        )
    ))

    # Chart layout
    fig.update_layout(
        title=(
            f"Product Pairs Bought Together ({month_text})"
            "<br><sup>Each square = two products bought in the same "
            "transaction. Hover to see the pair.</sup>"
        ),
        template="plotly_white",
        height=600,
        margin={"l": 170, "b": 130}
    )

    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(tickangle=-45)

    return fig


# Update heatmap when the selected month changes
@app.callback(
    Output("pairs-heatmap", "figure"),
    Input("pairs-month-dropdown", "value")
)
def update_heatmap(selected_month):
    return create_heatmap_figure(selected_month)


# Run application
if __name__ == "__main__":
    app.run(debug=True)
