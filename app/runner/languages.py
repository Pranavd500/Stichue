"""Language configurations."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class LanguageConfig:
    """Language runtime configuration."""
    id: str
    display_name: str
    image: str
    version: str
    source_file: str
    compile_cmd: Optional[str]
    run_cmd: str
    default_time_limit_ms: int
    default_memory_limit_mb: int


LANGUAGES = {
    "python": LanguageConfig(
        id="python",
        display_name="Python 3.11",
        image="stichue/runner-python:3.11",
        version="3.11.6",
        source_file="main.py",
        compile_cmd=None,
        run_cmd="python main.py",
        default_time_limit_ms=2000,
        default_memory_limit_mb=128,
    ),
    "javascript": LanguageConfig(
        id="javascript",
        display_name="Node.js 20",
        image="stichue/runner-node:20",
        version="20.10.0",
        source_file="main.js",
        compile_cmd=None,
        run_cmd="node main.js",
        default_time_limit_ms=2000,
        default_memory_limit_mb=128,
    ),
    "cpp": LanguageConfig(
        id="cpp",
        display_name="C++ (GCC 13)",
        image="stichue/runner-cpp:13",
        version="13.2.0",
        source_file="main.cpp",
        compile_cmd="g++ -std=c++17 -O2 -Wall main.cpp -o main",
        run_cmd="./main",
        default_time_limit_ms=1000,
        default_memory_limit_mb=256,
    ),
    "c": LanguageConfig(
        id="c",
        display_name="C (GCC 13)",
        image="stichue/runner-c:13",
        version="13.2.0",
        source_file="main.c",
        compile_cmd="gcc -O2 -Wall main.c -o main",
        run_cmd="./main",
        default_time_limit_ms=1000,
        default_memory_limit_mb=256,
    ),
    "java": LanguageConfig(
        id="java",
        display_name="Java 17",
        image="stichue/runner-java:17",
        version="17.0.1",
        source_file="Solution.java",
        compile_cmd="javac Solution.java",
        run_cmd="java Solution",
        default_time_limit_ms=3000,
        default_memory_limit_mb=512,
    ),
}


def get_language_config(language_id: str) -> Optional[LanguageConfig]:
    """Get language configuration by ID."""
    return LANGUAGES.get(language_id)
