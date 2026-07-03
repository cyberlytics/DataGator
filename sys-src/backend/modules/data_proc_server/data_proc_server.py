import os
import json
from typing import Optional

import redis
import uvicorn
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from logger_config import configure_logging
from modules.data_proc_server.utils.charts import ChartConfig, get_fig, validate_args

logger = configure_logging("data-proc-server")

mcp = FastMCP(
    "DataProcServer",
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=["data-proc-server:*", "localhost:*", "127.0.0.1:*"]
    )
)
app = mcp.sse_app()

REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = os.getenv("REDIS_PORT")
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    password=REDIS_PASSWORD,
    decode_responses=True
)


@mcp.tool()
def create_chart(
    chart_type: str, title: str, query_result_id: str, x_axis: str, y_axis: Optional[str] = None,
) -> str:
    """
    Generates an interactive plotly chart.

    Args:
        chart_type (str): Available chart types: "bar", "line", "scatter", "hist".
        title (str):  The title of the chart.
        query_result_id (str): The ID of the query result to visualize.
        x_axis (str): The column name of the data for the x-axis.
        y_axis (str): The column name of the data for the y-axis (None for histogram).

    Returns:
        str: Plotly json containing the chart info.
    """
    logger.info(f"Creating chart with type: {chart_type}, title: {title}, query_result_id: {query_result_id}, x_axis: {x_axis}, y_axis: {y_axis}")

    try:
        data = redis_client.get(f"query_result:{query_result_id}")
        if data is None:
            logger.warning(f"No data found for query_result_id: {query_result_id}")
            raise ValueError(f"No data found for query_result_id: {query_result_id}")
        elif isinstance(data, str):
            data = json.loads(data)
        elif isinstance(data, list):
            data = data
        
        chart_config = ChartConfig(
            chart_type=chart_type.strip().lower(),
            title=title,
            x_axis=x_axis,
            y_axis=y_axis,
            data=data,
        )

        logger.info(f"Validating arguments for chart: {title}")
        valid_config = validate_args(chart_config)
        
        logger.info(f"Argument validation successful for chart: {title}")
        x_series = [d[x_axis] for d in valid_config.data]
        if chart_type == "hist" and y_axis is None:
            y_series = None
        else:
            y_series = [d[y_axis] for d in valid_config.data]
        fig = get_fig(valid_config, x_series, y_series)
        fig.update_layout(title=dict(text=title))

        logger.info(f"Chart generation successful for chart: {title}")
        return fig.to_json()
    
    except Exception as e:
        logger.error(f"Chart generation failed for chart '{title}': {e}")
        raise RuntimeError(f"Chart generation failed: {e}")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
    # mcp.run(transport="sse")
