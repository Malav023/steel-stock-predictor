import logging 
import sys
from pathlib import Path

LOG_DIR=Path(__file__).resolve().parents[2] / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

def get_logger(name:str) -> logging.Logger: 
    
    logger=logging.getLogger(name)

    if logger.handlers: 
        return logger 
    
    logger.setLevel(logging.DEBUG)
    
    console=logging.StreamHandler(sys.stdout)
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT))
    logger.addHandler(console)

    from logging.handlers import RotatingFileHandler

    file_handler=RotatingFileHandler(
        LOG_DIR / "pipeline.log", 
        maxBytes=5*1024*1024,
        backupCount=3, 
        encoding="utf-8", 
    )
    
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT))
    logger.addHandler(file_handler)

    return logger