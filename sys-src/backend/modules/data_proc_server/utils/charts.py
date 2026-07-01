from dataclasses import dataclass, fields, replace
from typing import Optional
import plotly.graph_objects as go
from rapidfuzz import process, fuzz

@dataclass
class ChartConfig:
    chart_type: str
    title: str
    data: list[dict]
    x_axis: str
    y_axis: Optional[str] = None


supported_chart_types = {"bar", "line", "scatter", "hist"}
unsupported_chart_types = {"pie", "heatmap"}


def validate_args(config: ChartConfig) -> ChartConfig:
    """
    Evaluates whether the given arguments are valid and tries to fix invalid arguments.

    Args:
        config (ChartConfig): The arguments passed to generate the chart.

    Returns:
        ChartConfig: The validated arguments.
    
    Raises:
        ValueError: This means that a value is invalid and not fixable or missing.
    """
    correct_args = {}
    args_to_validate = [
        field.name for field in fields(config)
        if field.name not in ["title", "data"]
    ]
    # we only make an if statement for chart_config, because everything else is a data column
    for arg in args_to_validate:
        if arg == "chart_type":
            valid_args = supported_chart_types
            invalid_args = unsupported_chart_types
        else:
            valid_args = set(config.data[0].keys()) if config.data else {}
            invalid_args = {}
        arg_value = getattr(config, arg)
        if arg_value is None:
            continue
        correct_value = _get_correct_arg(arg_value, valid_args, invalid_args)
        if correct_value:
            correct_args[arg] = correct_value
        else:
            raise ValueError(f"Invalid value for {arg}: {arg_value}")
        
    correct_args = replace(config, **correct_args)
    # check if all necessary columns are given
    missing = []
    if correct_args.x_axis is None:
        missing.append("x_axis")
    # for barchart, y_axis can be None
    if correct_args.chart_type not in ["bar", "hist"] and correct_args.y_axis is None:
        missing.append("y_axis")
    if missing:
        raise ValueError(f"Missing value for {missing}")

    return correct_args


def _get_correct_arg(llm_input:str, valid_args: set[str], invalid_args: set[str]) -> str | None:
    """
    Helper function to get the correct argument value.
    
    Args:
        llm_input (str): The given value for the argument by the llm.
        valid_args (set[str]): The valid arguments.
        invalid_args (set[str]): Explicitely invalid arguments.

    Returns:
        str | None: The correct argument value if possible, else None.
    """
    if llm_input in valid_args:
        return llm_input
    elif llm_input in invalid_args:
        return None
    # fuzzy matching using levenshtein distance
    else:
        result = process.extractOne(llm_input, valid_args, scorer=fuzz.WRatio)
        if result:
            best_match, score, _ = result
            if score >= 75:
                return best_match
    return None


def get_fig(config: ChartConfig, x_series: list, y_series: list) -> go.Figure:
    """
    Selects the corresponding plotly class 
    for the desired chart type and builds the figure.

    Args:
        config (ChartConfig): The chart config.
        x_series (list): The data for the x-axis.
        y_series (list): The data for the y-axis.

    Returns:
        fig (go.Figure): The plotly figure for the correct chart type.
    """
    match config.chart_type:
        case "bar":
            if y_series is None:
                y_series = list(range(len(x_series)))
            fig = go.Figure(
                data=[go.Bar(x=x_series, y=y_series)],
                layout=go.Layout(xaxis=dict(type="category"))
            )
        case "line":
            fig = go.Figure(
                data=[go.Scatter(x=x_series, y=y_series, mode='lines')]
            )
        case "scatter":
            fig = go.Figure(
                data=[go.Scatter(x=x_series, y=y_series, mode='markers')]
            )
        case "hist":
            fig = go.Figure(
                data=[go.Histogram(x=x_series)]
            )

    return fig
