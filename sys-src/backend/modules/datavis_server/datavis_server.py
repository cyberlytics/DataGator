from mcp.server.fastmcp import FastMCP
import plotly.graph_objects as go
import plotly.io as pio
import json

mcp = FastMCP("DataVisRuntime")

@mcp.tool()
def plot_bar(data, x, y):
    x_series = [d[x] for d in data]
    y_series = [d[y] for d in data]
    fig = go.Figure([go.Bar(x=x_series, y=y_series)],
                    layout=go.Layout(
                        xaxis=dict(type="category")
                        )
                    )
    fig_json = fig.to_json()
    return fig_json

if __name__ == "__main__":
    data = [
        {"monat": "2026-01", "umsatz": 15200.50, "region": "Nord"},
        {"monat": "2026-02", "umsatz": 18400.00, "region": "Nord"},
        {"monat": "2026-03", "umsatz": 21000.75, "region": "Süd"}
    ]
    
    plot_bar(data, "monat", "umsatz")