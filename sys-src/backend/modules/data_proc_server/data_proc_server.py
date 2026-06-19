import json

import uvicorn
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from modules.data_proc_server.utils.charts import ChartConfig, get_plotly_json

mcp = FastMCP(
    "DataProcServer",
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=["data-proc-server:*", "localhost:*", "127.0.0.1:*"]
    )
)
app = mcp.sse_app()


@mcp.tool()
def create_chart(
    chart_type: str, title: str, x_series: str, y_series: str, data_json: str = None
) -> str:
    """
    Generates an interactive plotly chart.

    Args:
        chart_type (str): currently, only 'bar' is supported.
        title (str):  The title of the chart.
        x_series (str): The name column name of the data for the x-axis.
        y_series (str): The name column name of the data for the y-axis.
        data_json (str): LEAVE THIS BLANK. The system will inject the data.

    Returns:
        str: Plotly json containing the chart info.
    """
    chart_config = ChartConfig(
        chart_type=chart_type,
        title=title,
        x_series=x_series,
        y_series=y_series,
        data=json.loads(data_json),
    )
    fig = get_plotly_json(chart_config)
    return fig


if __name__ == "__main__":
    uvicorn.run(mcp.sse_app(), host="0.0.0.0", port=8001)
    # mcp.run(transport="sse")
