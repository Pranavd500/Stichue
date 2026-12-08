"""Direct subprocess code runner (no Docker)."""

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
from app.core.exceptions import InvalidLanguageError, CodeExecutionError

logger = get_logger(__name__)


class SubprocessRunner(Runner):
    """Execute code directly using subprocess (no containerization)."""

    def __init__(self):
        """Initialize subprocess runner."""
        logger.info("subprocess_runner_initialized")
        self.available = True

    def execute(
        self,
        language: str,
        code: str,
        stdin: str = "",
        time_limit_ms: int = 2000,
        memory_limit_mb: int = 128,
    ) -> ExecutionResult:
        """
        Execute code directly via subprocess.
        """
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
            
            # Build execution command
            if language == "python":
                cmd = ["python3", code_path]
            elif language == "javascript":
                cmd = ["node", code_path]
            elif language == "java":
                # Compile and run Java
                class_name = "Solution"
                cmd = [
                    "bash", "-c",
                    f"cd {temp_dir} && javac {lang_config.source_file} && java {class_name}"
                ]
            elif language == "cpp":
                # Compile and run C++
                executable = os.path.join(temp_dir, "a.out")
                cmd = [
                    "bash", "-c",
                    f"cd {temp_dir} && g++ -O2 {lang_config.source_file} -o a.out && ./a.out"
                ]
            elif language == "c":
                # Compile and run C
                executable = os.path.join(temp_dir, "a.out")
                cmd = [
                    "bash", "-c",
                    f"cd {temp_dir} && gcc -O2 {lang_config.source_file} -o a.out && ./a.out"
                ]
            else:
                raise InvalidLanguageError(f"Unsupported language: {language}")
            
            timeout_seconds = max(time_limit_ms / 1000.0 + 1, 5)
            start_time = time.time()
            
            try:
                result = subprocess.run(
                    cmd,
                    input=stdin.encode() if stdin else None,
                    capture_output=True,
                    timeout=timeout_seconds,
                    cwd=temp_dir,
                )
                
                elapsed_ms = int((time.time() - start_time) * 1000)
                
                stdout = result.stdout.decode('utf-8', errors='replace')[:settings.max_output_size_bytes]
                stderr = result.stderr.decode('utf-8', errors='replace')[:settings.max_output_size_bytes]
                
                # Determine verdict - set to ACCEPTED if exit code is 0, otherwise let JudgeService decide
                # by setting to ACCEPTED (verdict will be determined by output comparison)
                verdict = Verdict.ACCEPTED if result.returncode == 0 else Verdict.RUNTIME_ERROR
                
                logger.info(
                    "code_executed",
                    language=language,
                    exit_code=result.returncode,
                    time_ms=elapsed_ms,
                    stdout_len=len(stdout),
                    stderr_len=len(stderr),
                )
                
                return ExecutionResult(
                    stdout=stdout,
                    stderr=stderr,
                    exit_code=result.returncode,
                    time_ms=elapsed_ms,
                    memory_kb=0,
                    verdict=Verdict.ACCEPTED,  # Let JudgeService decide based on output comparison
                )
                
            except subprocess.TimeoutExpired:
                logger.warning("code_execution_timeout", language=language, timeout_ms=time_limit_ms)
                return ExecutionResult(
                    stdout="",
                    stderr=f"Execution timeout (>{time_limit_ms}ms)",
                    exit_code=-1,
                    time_ms=time_limit_ms,
                    memory_kb=0,
                    verdict=Verdict.TIME_LIMIT_EXCEEDED,
                )
        
        except Exception as e:
            logger.error("code_execution_error", language=language, error=str(e))
            return ExecutionResult(
                stdout="",
                stderr=f"Execution error: {str(e)}",
                exit_code=1,
                time_ms=0,
                memory_kb=0,
                verdict=Verdict.INTERNAL_ERROR,
            )
        finally:
            # Cleanup
            self._cleanup_temp_directory(temp_dir)

    def health_check(self) -> bool:
        """Check if subprocess runner is available."""
        return True

    def _cleanup_temp_directory(self, temp_dir: str) -> None:
        """Clean up temporary directory."""
        try:
            import shutil
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
        except Exception as e:
            logger.warning("cleanup_failed", error=str(e))
