from dataclasses import replace

import pytest
from pygments.lexers import go

from modules.data_proc_server.utils.charts import ChartConfig, validate_args, get_fig
@pytest.fixture
def base_config():
    return ChartConfig(
        chart_type="bar",
        title="Test Data",
        data=[{"location": "Times Square", "trips": 200}],
        x_axis="location",
        y_axis="trips"
    )

#### Testing different scenarios for the validate_args function (valid and invalid arguments)

def test_validate_args_valid_config(base_config):
    result = validate_args(base_config)
    assert result.chart_type == "bar"
    assert result.x_axis == "location"
    assert result.y_axis == "trips"

def test_validate_args_slightly_wrong_chart_type(base_config):
    config = replace(base_config, chart_type="barchart")
    result = validate_args(config)
    assert result.chart_type == "bar"
    assert result.x_axis == "location"
    assert result.y_axis == "trips"

def test_validate_args_unsupported_chart(base_config):
    config = replace(base_config, chart_type="pie")
    with pytest.raises(ValueError, match="Invalid value for chart_type: pie"):
        validate_args(config)

def test_validate_args_missing_x_axis(base_config):
    config = replace(base_config, x_axis=None)
    with pytest.raises(ValueError, match="Missing value for \['x_axis'\]"):
        validate_args(config)

def test_validate_args_missing_y_axis_hist(base_config):
    config = replace(base_config, chart_type="hist", y_axis=None)
    result = validate_args(config)
    assert result.chart_type == "hist"
    assert result.x_axis == "location"

def test_validate_args_missing_y_axis_line(base_config):
    config = replace(base_config, chart_type="line", y_axis=None)
    with pytest.raises(ValueError, match="Missing value for \['y_axis'\]"):
        validate_args(config)

def test_validate_args_empty_data(base_config):
    config = replace(base_config, data=None)
    with pytest.raises(ValueError):
        validate_args(config)

#### Testing the get_fig function (basic functionality + generation of y_series if empty)

def test_get_fig_basic_bar(base_config):
    fig = get_fig(base_config, x_series = ["Times Square"], y_series= [200])
    assert fig.data[0].type == 'bar'

def test_get_fig_basic_empty_y_axis_hist(base_config):
    fig = get_fig(replace(base_config, chart_type="hist"), x_series = ["Times Square"], y_series = None)
    assert fig.data[0].type == 'histogram'

def test_get_fig_wrong_type(base_config):
    with pytest.raises(TypeError):
        get_fig(replace(base_config, chart_type="pie"), x_series = ["Times Square"])