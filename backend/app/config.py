from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_USER: str = "xiangyi"
    DB_PASSWORD: str = "xiangyi_dev"
    DB_NAME: str = "xiangyi"

    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str = "xiangyi_dev"

    JWT_SECRET: str = "dev_secret_change_in_production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    GPU_SERVER_IP: str = "localhost"

    # ==========================================
    # LLM API 配置（轻量化验证阶段）
    # ==========================================
    LLM_PROVIDER: str = "aliyun"  # aliyun | zhipu | deepseek | openai | vllm
    LLM_API_KEY: str = ""  # API Key
    LLM_MODEL: str = "qwen-plus"  # 模型名称
    LLM_BASE_URL: str = ""  # 可选，留空使用默认地址
    
    # ==========================================
    # vLLM 配置（自部署阶段，暂时不用）
    # ==========================================
    VLLM_WESTERN_URL: str = "http://localhost:8000/v1"
    VLLM_TCM_URL: str = "http://localhost:8001/v1"
    VLLM_ASR_URL: str = "http://localhost:8002/v1"

    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_PASSWORD: str = "xiangyi_neo4j"

    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "xiangyi-media"

    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "乡医智守"
    VERSION: str = "0.1.0"

    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:8080"]

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def sync_database_url(self) -> str:
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def redis_url(self) -> str:
        return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/0"


settings = Settings()
