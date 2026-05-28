from loguru import logger

from logger_config import configure_logging


def main():
    configure_logging()
    logger.info("Hello World")
    print("Hello from backend!")


if __name__ == "__main__":
    main()
