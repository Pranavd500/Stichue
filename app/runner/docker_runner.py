"""Docker-based code runner using CLI."""

import subprocess
import tempfile
import time
import os
from pathlib import Path

from app.runner.base import Runner, ExecutionResult
from app.runner.languages import LANGUAGES, get_language_config
from app.schemas import Verdict
from app.core.config import settings
from app.core.logging import get_logger
from app.core.exceptions import InvalidLanguageError, DockerError, CodeExecutionError

logger = get_logger(__name__)


class DockerRunner(Runner):
    """Execute code using Docker containers via CLI."""

    def __init__(self):
        """Initialize Docker runner by testing CLI availability."""
        try:
            # Test if docker CLI is available
            result = subprocess.run(
                ["docker", "version"],
                capture_output=True,
                timeout=5,
                check=True,
            )
            logger.info("docker_cli_available")
            self.available = True
        except Exception as e:
            logger.warning("docker_cli_unavailable", error=str(e))
            self.available = False

    def execute(
        self,
        language: str,
        code: str,
        stdin: str = "",
        time_limit_ms: int = 2000,
        memory_limit_mb: int = 128,
    ) -> ExecutionResult:
        """
        Execute code in isolated Docker container using CLI.
        """
        if not self.available:
            raise DockerError("Docker CLI not available")
        
        # Validate language
        lang_config = get_language_config(language)
        if not lang_config:
            raise InvalidLanguageError(f"Unsupported language: {language}")
        
        # Validate code size
        if len(code) > settings.max_code_size_bytes:
            return ExecutionResult(
                stdout="",
                stderr="Code size exceeds limit",
                exit_code=1,
                time_ms=0,
                memory_kb=0,
                verdict=Verdict.INTERNAL_ERROR,
            )
        
        # Create temp directory
        temp_dir = tempfile.mkdtemp(prefix="stichue_")
        
        try:
            # Write code to file
            code_path = os.path.join(temp_dir, lang_config.source_file)
            with open(code_path, 'w') as f:
                f.write(code)
            
            # Prepare Docker command
            timeout_seconds = max(int(time_limit_ms / 1000) + 2, 5)
            
            # Build docker run command
            cmd = [
                "docker", "run",
                "--rm",
                "--network", "none",
                "--cap-drop", "ALL",
                "--security-opt", "no-new-privileges",
                "--read-only",
                "--tmpfs", "/tmp:size=10m,noexec",
                f"--memory={memory_limit_mb}m",
                f"--memswap={memory_limit_mb}m",
                f"--cpus=0.5",
                "--pids-limit", "64",
                "--volume", f"{temp_dir}:/workspace:rw",
                "--workdir", "/workspace",
                f"--timeout={timeout_seconds}",
                lang_config.image,
                lang_config.run_cmd,
            ]
            
            start_time = time.time()
            
            # Run container
            result = subprocess.run(
                cmd,
                input=stdin.encode() if stdin else None,
                capture_output=True,
                timeout=timeout_seconds + 1,
            )
            
            elapsed_ms = int((time.time() - start_time) * 1000)
            
            stdout = result.stdout.decode('utf-8', errors='replace')[:settings.max_output_size_bytes]
            stderr = result.stderr.decode('utf-8', errors='replace')[:settings.max_output_size_bytes]
            
            logger.info(
                "code_executed",
                language=language,
                exit_code=result.returncode,
                time_ms=elapsed_ms,
            )
            
            return ExecutionResult(
                stdout=stdout,
                stderr=stderr,
                exit_code=result.returncode,
                time_ms=elapsed_ms,
                memory_kb=0,  # Not easily tracked via CLI
                verdict=Verdict.ACCEPTED if result.returncode == 0 else Verdict.RUNTIME_ERROR,
            )
            
        except subprocess.TimeoutExpired:
            logger.error("code_execution_timeout", language=language, timeout_ms=time_limit_ms)
            return ExecutionResult(
                stdout="",
                stderr="Execution timeout",
                exit_code=-1,
                time_ms=time_limit_ms,
                memory_kb=0,
                verdict=Verdict.TIME_LIMIT_EXCEEDED,
            )
        except Exception as e:
            logger.error("code_execution_error", language=language, error=str(e))
            raise DockerError(f"Code execution failed: {str(e)}")
        finally:
            # Cleanup
            self._cleanup_temp_directory(temp_dir)

    def health_check(self) -> bool:
        """Check if Docker CLI is available."""
        return self.available

    def _cleanup_temp_directory(self, temp_dir: str) -> None:
        """Clean up temporary directory."""
        try:
            import shutil
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
        except Exception as e:
            logger.warning("cleanup_failed", error=str(e))
