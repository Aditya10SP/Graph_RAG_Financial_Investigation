"""Application configuration."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""
    
    # Groq API Configuration
    groq_api_key: Optional[str] = None
    
    # Ollama Configuration (Fallback)
    ollama_base_url: str = "http://localhost:11434"
    ollama_model_reasoning: str = "llama3.2:latest"
    ollama_model_fast: str = "qwen2.5:1.5b"
    
    # Application
    environment: str = "development"
    debug: bool = True
    
    # Database
    database_url: str = "sqlite:///./data/financial_crime.db"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # ChromaDB
    chroma_persist_dir: str = "./data/chromadb"
    
    # Graph Storage
    graph_path: str = "./data/financial_graph.graphml"
    
    # Security
    secret_key: str = "change_this_to_a_random_secret_key_in_production"
    jwt_expiration_hours: int = 1
    
    # Performance
    max_graph_traversal_depth: int = 6
    graph_traversal_timeout_seconds: int = 5
    chromadb_query_timeout_ms: int = 500
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
