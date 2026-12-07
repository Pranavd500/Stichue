"""Runner utility functions."""

import tempfile
import os
import shutil
from app.core.logging import get_logger

logger = get_logger(__name__)


def create_temp_directory() -> str:
    """Create a temporary directory for code execution."""
    return tempfile.mkdtemp(prefix="stichue_")


def cleanup_temp_directory(path: str) -> None:
    """
    Clean up temporary directory safely.
    
    Uses shutil.rmtree for recursive deletion.
    """
    try:
        if os.path.exists(path):
            shutil.rmtree(path)
            logger.debug("temp_directory_cleaned", path=path)
    except Exception as e:
        logger.error("temp_cleanup_failed", path=path, error=str(e))


def write_code_file(directory: str, filename: str, code: str) -> str:
    """
    Write code to file in directory.
    
    Args:
        directory: Target directory
        filename: Filename (e.g., main.py)
        code: Source code content
        
    Returns:
        Full path to written file
    """
    file_path = os.path.join(directory, filename)
    with open(file_path, 'w') as f:
        f.write(code)
    return file_path


def read_file_safe(path: str, max_size: int = 65536) -> str:
    """
    Read file with size limit.
    
    Prevents reading huge files and handles errors gracefully.
    
    Args:
        path: File path
        max_size: Maximum bytes to read
        
    Returns:
        File contents (truncated if exceeds max_size)
    """
    if not os.path.exists(path):
        return ""
    
    try:
        with open(path, 'r', errors='replace') as f:
            return f.read(max_size)
    except Exception as e:
        logger.error("file_read_failed", path=path, error=str(e))
        return ""
