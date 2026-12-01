import logging
import os
from pathlib import Path


def configure_logging() -> logging.Logger:
    base_dir = Path(os.getenv("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "JARVIS"
    base_dir.mkdir(parents=True, exist_ok=True)
    log_path = base_dir / "jarvis.log"

    logger = logging.getLogger("jarvis")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not any(isinstance(handler, logging.FileHandler) and handler.baseFilename == str(log_path) for handler in logger.handlers):
        formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

    logger.info("JARVIS logging initialized")
    return logger
