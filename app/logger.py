import logging
import sys


def setup_logger() -> logging.Logger:
    """Configure the application logger for structured output."""
    logger = logging.getLogger("axpo_aemet")
    logger.setLevel(logging.INFO)

    # Prevent duplicate logs if called multiple times
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


# Create a global logger instance
logger = setup_logger()