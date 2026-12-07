<<<<<<< HEAD
"""Docker-based code runner using CLI."""

import subprocess
=======
"""Docker-based code runner."""

import docker
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a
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
<<<<<<< HEAD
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
=======
    """Execute code using Docker containers."""

    def __init__(self):
        """Initialize Docker runner."""
        try:
            # Try to connect using the socket path
            self.client = docker.from_env()
            # Test connection
            self.client.ping()
            logger.info("docker_client_initialized")
        except Exception as e:
            logger.error("docker_initialization_failed", error=str(e))
            raise DockerError(f"Failed to connect to Docker: {str(e)}")
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a

    def execute(
        self,
        language: str,
        code: str,
        stdin: str = "",
        time_limit_ms: int = 2000,
        memory_limit_mb: int = 128,
    ) -> ExecutionResult:
        """
<<<<<<< HEAD
        Execute code in isolated Docker container using CLI.
        """
        if not self.available:
            raise DockerError("Docker CLI not available")
        
=======
        Execute code in isolated Docker container.
        
        Steps:
        1. Validate language
        2. Get language config
        3. Create temp directory
        4. Compile if needed
        5. Run with security limits
        6. Collect metrics
        7. Cleanup
        """
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a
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
            
<<<<<<< HEAD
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
=======
            # Compile if needed
            if lang_config.compile_cmd:
                compile_result = self._compile(
                    lang_config,
                    temp_dir,
                    time_limit_ms,
                    memory_limit_mb,
                )
                if compile_result.exit_code != 0:
                    return ExecutionResult(
                        stdout=compile_result.stdout,
                        stderr=compile_result.stderr,
                        exit_code=compile_result.exit_code,
                        time_ms=compile_result.time_ms,
                        memory_kb=compile_result.memory_kb,
                        verdict=Verdict.COMPILE_ERROR,
                    )
            
            # Run container
            exec_result = self._run_container(
                lang_config,
                temp_dir,
                stdin,
                time_limit_ms,
                memory_limit_mb,
            )
            
            return exec_result
            
        except DockerError as e:
            logger.error("docker_execution_error", error=str(e), language=language)
            raise
        finally:
            # Cleanup
            self._cleanup_temp_directory(temp_dir)

    def health_check(self) -> bool:
        """Check if Docker daemon is accessible."""
        try:
            self.client.ping()
            return True
        except Exception as e:
            logger.error("docker_health_check_failed", error=str(e))
            return False

    def _compile(
        self,
        lang_config,
        temp_dir: str,
        time_limit_ms: int,
        memory_limit_mb: int,
    ) -> ExecutionResult:
        """
        Compile code if language requires it.
        
        Returns ExecutionResult with compile output.
        """
        logger.info("compilation_started", language=lang_config.id)
        
        try:
            start_time = time.time()
            
            container = self.client.containers.run(
                image=lang_config.image,
                command=f"sh -c '{lang_config.compile_cmd}'",
                detach=True,
                volumes={temp_dir: {'bind': '/workspace', 'mode': 'rw'}},
                working_dir='/workspace',
                
                # Security
                network_mode='none',
                cap_drop=['ALL'],
                security_opt=['no-new-privileges'],
                
                # Resources
                mem_limit=f'{memory_limit_mb}m',
                memswap_limit=f'{memory_limit_mb}m',
                cpu_quota=50000,
                pids_limit=64,
                
                # Timeout
                timeout=int(time_limit_ms / 1000) + 5,
            )
            
            # Wait for container
            exit_code = container.wait(timeout=int(time_limit_ms / 1000) + 5)
            elapsed_ms = int((time.time() - start_time) * 1000)
            
            # Get logs
            stdout = container.logs(stdout=True, stderr=False).decode()[:settings.max_output_size_bytes]
            stderr = container.logs(stdout=False, stderr=True).decode()[:settings.max_output_size_bytes]
            
            # Cleanup container
            container.remove(force=True)
            
            logger.info(
                "compilation_completed",
                language=lang_config.id,
                exit_code=exit_code,
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a
                time_ms=elapsed_ms,
            )
            
            return ExecutionResult(
                stdout=stdout,
                stderr=stderr,
<<<<<<< HEAD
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
=======
                exit_code=exit_code,
                time_ms=elapsed_ms,
                memory_kb=0,  # Not tracked for compile phase
                verdict=Verdict.ACCEPTED if exit_code == 0 else Verdict.COMPILE_ERROR,
            )
            
        except Exception as e:
            logger.error("compilation_error", language=lang_config.id, error=str(e))
            raise DockerError(f"Compilation failed: {str(e)}")

    def _run_container(
        self,
        lang_config,
        temp_dir: str,
        stdin: str,
        time_limit_ms: int,
        memory_limit_mb: int,
    ) -> ExecutionResult:
        """
        Run code in container with strict limits.
        
        Security measures:
        - No network access (--network none)
        - Drop all capabilities (--cap-drop ALL)
        - No privilege escalation (--security-opt no-new-privileges)
        - Read-only root filesystem + tmpfs /tmp
        - Non-root user
        - Memory + CPU + PID limits
        """
        logger.info("execution_started", language=lang_config.id)
        
        try:
            start_time = time.time()
            
            # Create container
            container = self.client.containers.run(
                image=lang_config.image,
                command=lang_config.run_cmd,
                stdin_open=True,
                detach=True,
                
                # Security hardening
                network_mode='none',
                cap_drop=['ALL'],
                security_opt=['no-new-privileges'],
                read_only=True,
                tmpfs={'/tmp': 'size=10m,noexec'},
                
                # Resource limits
                mem_limit=f'{memory_limit_mb}m',
                memswap_limit=f'{memory_limit_mb}m',
                cpu_quota=50000,
                pids_limit=64,
                
                # Volumes
                volumes={temp_dir: {'bind': '/workspace', 'mode': 'ro'}},
                working_dir='/workspace',
            )
            
            # Send stdin
            sock = container.attach_socket(params={'stdin': 1, 'stream': 1})
            sock.sendall(stdin.encode())
            sock.close()
            
            # Wait with timeout
            timeout_seconds = time_limit_ms / 1000
            exit_code = None
            timed_out = False
            
            try:
                exit_code = container.wait(timeout=timeout_seconds)
            except Exception:
                # Timeout occurred
                timed_out = True
                container.kill()
                exit_code = -1
            
            elapsed_ms = int((time.time() - start_time) * 1000)
            
            # Get logs (truncated)
            stdout = container.logs(stdout=True, stderr=False).decode()[:settings.max_output_size_bytes]
            stderr = container.logs(stdout=False, stderr=True).decode()[:settings.max_output_size_bytes]
            
            # Check OOM
            inspect = container.attrs
            oom_killed = inspect.get('State', {}).get('OOMKilled', False)
            
            # Cleanup
            container.remove(force=True)
            
            # Determine verdict
            verdict = self._determine_verdict(exit_code, timed_out, oom_killed)
            
            logger.info(
                "execution_completed",
                language=lang_config.id,
                exit_code=exit_code,
                time_ms=elapsed_ms,
                verdict=verdict.value,
                timed_out=timed_out,
                oom_killed=oom_killed,
            )
            
            return ExecutionResult(
                stdout=stdout,
                stderr=stderr,
                exit_code=exit_code,
                time_ms=elapsed_ms,
                memory_kb=0,  # TODO: Extract from cgroups
                verdict=verdict,
                timed_out=timed_out,
                oom_killed=oom_killed,
            )
            
        except Exception as e:
            logger.error("execution_error", language=lang_config.id, error=str(e))
            raise DockerError(f"Execution failed: {str(e)}")

    def _determine_verdict(self, exit_code: int, timed_out: bool, oom_killed: bool) -> Verdict:
        """Determine verdict from execution metrics."""
        if timed_out:
            return Verdict.TIME_LIMIT_EXCEEDED
        
        if oom_killed:
            return Verdict.MEMORY_LIMIT_EXCEEDED
        
        if exit_code != 0:
            return Verdict.RUNTIME_ERROR
        
        return Verdict.ACCEPTED

    def _cleanup_temp_directory(self, path: str) -> None:
        """Clean up temporary directory safely."""
        try:
            import shutil
            if os.path.exists(path):
                shutil.rmtree(path)
                logger.debug("temp_directory_cleaned", path=path)
        except Exception as e:
            logger.error("temp_cleanup_failed", path=path, error=str(e))
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a
