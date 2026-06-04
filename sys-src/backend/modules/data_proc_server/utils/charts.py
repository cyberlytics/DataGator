from dataclasses import dataclass
import plotly.graph_objects as go

@dataclass
class ChartConfig:
    chart_type: str
    title: str
    x_series: str
    y_series: str
    data: list[dict]

def get_plotly_json(config: ChartConfig) -> str:
    """
    Selects the corresponding plotting function 
    for the desired chart type and executes it.

    Args:
        config (ChartConfig): The chart config.
    
    Returns:
        str: Plotly json containing the chart info.
    """
    try:
        plot_fn = globals().get(f"_plot_{config.chart_type}")
    except Exception as e:
        return f"Error: {e}"
    return plot_fn(config)


def _plot_bar(args:ChartConfig) -> str:
    """Generates a bar chart."""
    x_series = [d[args.x_series] for d in args.data]
    y_series = [d[args.y_series] for d in args.data]
    fig = go.Figure([go.Bar(x=x_series, y=y_series)],
                    layout=go.Layout(
                        xaxis=dict(type="category")
                        )
                    )
    fig.update_layout(title=dict(text=args.title))
    return fig.to_json()
