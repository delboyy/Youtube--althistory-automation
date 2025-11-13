"""
Logging Utility Module

Provides centralized logging functionality for the video generation pipeline.
Logs are saved to output/logs/ with timestamps and phase information.
"""

import logging
import os
from pathlib import Path
from datetime import datetime
from typing import Optional


def setup_logger(log_dir: Optional[str] = None, log_level: int = logging.INFO) -> logging.Logger:
    """
    Set up logger for the video generation pipeline.
    
    Args:
        log_dir: Directory for log files (defaults to output/logs/)
        log_level: Logging level (default: INFO)
        
    Returns:
        Configured logger instance
    """
    if log_dir is None:
        log_dir = Path(__file__).parent.parent.parent / "output" / "logs"
    
    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Create log filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"generation_{timestamp}.log"
    
    # Configure logger
    logger = logging.getLogger("alt_history_sleep")
    logger.setLevel(log_level)
    
    # Remove existing handlers
    logger.handlers = []
    
    # File handler
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(log_level)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    return logger


def get_logger() -> logging.Logger:
    """
    Get the default logger instance.
    
    Returns:
        Logger instance
    """
    logger = logging.getLogger("alt_history_sleep")
    if not logger.handlers:
        return setup_logger()
    return logger

