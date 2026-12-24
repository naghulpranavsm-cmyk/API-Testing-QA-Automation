"""Write logs to logs/application.log and the console."""

import logging
from pathlib import Path


def setup_logging() -> logging.Logger:
    logger = logging.getLogger("api")
    if not logger.handlers:
        path = Path("logs/application.log")
        path.parent.mkdir(exist_ok=True)
        formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        for handler in (logging.FileHandler(path), logging.StreamHandler()):
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger
