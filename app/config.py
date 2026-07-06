import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # API Settings
    APP_NAME: str = "Automated Green Software Auditor (AGSA)"
    API_V1_STR: str = "/api/v1"
    
    # LLM Configuration (FOSS, Local runtime via Ollama or vLLM)
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "deepseek-coder:6.7b-instruct")
    LLM_TEMPERATURE: float = 0.1
    
    # Static Profiler settings
    DEFAULT_REPO_PATH: str = os.getenv("DEFAULT_REPO_PATH", "c:/xampp/htdocs/agsa")
    
    # Remediation Settings
    REMEDIATION_BRANCH_PREFIX: str = "agsa-remediation-"
    
    # Reports output
    REPORT_OUTPUT_DIR: str = os.getenv("REPORT_OUTPUT_DIR", "c:/xampp/htdocs/agsa/reports")

    class Config:
        env_prefix = "AGSA_"
        case_sensitive = True

settings = Settings()
