
from dash import Dash, html, dcc, Input, Output
import plotly.graph_objects as go
from prototypes.amelia_heatmap import get_pair_data, get_pairs, get_pair_matrix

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

    month_text = "All Months" if selected_month == "All" else selected_month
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

    # Create heatmap
    fig = go.Figure(go.Heatmap(
        z=matrix.values,
        x=matrix.columns,
        y=matrix.index,
        colorscale="Purples",
        hoverongaps=False,
        colorbar={"title": "Times bought together"},
        hovertemplate="%{y} + %{x}<br>%{z} transactions<extra></extra>"
    ))

    # Chart layout
    fig.update_layout(
        title=f"Product Pairs Bought Together ({month_text})",
        template="plotly_white",
        height=650,
        margin={"l": 260, "b": 200}
    )

    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(tickangle=-40)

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
