import os
import sys

from loguru import logger

# Log Ordner
LOG_DIR = os.getenv("LOG_DIR", "/app/logs")
os.makedirs(LOG_DIR, exist_ok=True)


def configure_logging(service: str, level: str = "INFO"):
    logger.remove()
    logger.add(
        sys.stderr,
        level=level,
        colorize=True,
        enqueue=True,
        format="<green>{time:MMMM D, YYYY HH:mm:ss}</green> > |"
        " <level>{level: <8}</level> |"
        " <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> -"
        " <level>{message}</level> |"
        " {extra} ",
    )
    # logs to file
    logger.add(
        f"{LOG_DIR}/{service}.log",
        level=level,
        rotation="10 MB",
        retention="7 days",
        enqueue=True,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {function}:{line} - {message}",
    )
    return logger
