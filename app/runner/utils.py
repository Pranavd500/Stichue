"""Runner utility functions."""

import tempfile
import os
from pathlib import Path


def create_temp_directory() -> str:
    """Create a temporary directory for code execution."""
    return tempfile.mkdtemp(prefix="stichue_")


def cleanup_temp_directory(path: str) -> None:
    """Clean up temporary directory."""
    # TODO: Implement safe cleanup with retry logic
    pass


def write_code_file(directory: str, filename: str, code: str) -> str:
    """Write code to file in directory."""
    file_path = os.path.join(directory, filename)
    with open(file_path, 'w') as f:
        f.write(code)
    return file_path


def read_file_safe(path: str, max_size: int = 65536) -> str:
    """Read file with size limit."""
    if not os.path.exists(path):
        return ""
    
    with open(path, 'r', errors='replace') as f:
        return f.read(max_size)
