import sys

from loguru import logger


def configure_logging(level: str = "INFO"):
    logger.remove(0)
    logger.add(
        sys.stderr,
        level=level,
        colorize=True,
        enqueue=True,
        format="<green>{time:MMMM D, YYYY > HH:mm:ss}</green> |"
        " <level>{level: <8}</level> |"
        " <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> -"
        " <level>{message}</level> |"
        " {extra} ",
    )
    return logger


# if logs should be logged to file add below
