from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application configuration from environment variables."""
    
    # App
    app_name: str = "Stichue"
    app_version: str = "0.1.0"
    debug: bool = False
    
    # Database
    database_url: str = "postgresql://stichue:dev_password@localhost/stichue"
    
    # Redis
    redis_url: str = "redis://localhost:6379"
    
    # Execution limits
    default_time_limit_ms: int = 2000
    default_memory_limit_mb: int = 128
    max_code_size_bytes: int = 65536  # 64 KB
    max_output_size_bytes: int = 65536  # 64 KB
    
    # Rate limiting
    rate_limit_enabled: bool = True
    rate_limit_requests_per_minute: int = 5
    
    # Docker
    docker_socket_path: str = "/var/run/docker.sock"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
