# Phase 1: 架构设计与基础搭建 - 实施文档

## 🎯 本阶段目标

1. 创建新的项目目录结构
2. 设置配置管理和环境变量
3. 配置数据库迁移工具（Alembic）
4. 创建基础的核心模块
5. 设置开发环境和工具

## 📋 任务清单

- [x] 1. 创建新的项目目录结构
- [ ] 2. 后端基础架构搭建
  - [ ] 配置管理（Pydantic Settings）
  - [ ] 日志配置
  - [ ] 异常处理
  - [ ] 依赖注入
  - [ ] 数据库连接和会话管理
  - [ ] Alembic 数据库迁移配置
- [ ] 3. 前端基础架构搭建
  - [ ] Vite + Vue 3 + TypeScript 项目初始化
  - [ ] 目录结构创建
  - [ ] 基础配置（ESLint, Prettier）
- [ ] 4. DevOps 基础
  - [ ] Dockerfile 创建
  - [ ] Docker Compose 配置
  - [ ] 环境变量配置模板

## 🔨 实施步骤

### 步骤 1: 创建新的项目目录结构

首先创建新的项目目录结构，保留原有代码作为备份：

```bash
# 在项目根目录执行
mkdir -p new-hr-system/{backend,frontend,infrastructure,docs}
cd new-hr-system

# 创建后端目录结构
mkdir -p backend/app/{core,api/v1,services,repositories,models,schemas,db}
mkdir -p backend/tests/{unit,integration,e2e}
mkdir -p backend/scripts
mkdir -p backend/logs
mkdir -p backend/alembic/versions

# 创建前端目录结构
mkdir -p frontend/src/{router,stores,api,types,components/{common,forms,charts},views,composables,utils,styles,directives}
mkdir -p frontend/tests/{unit,e2e}
mkdir -p frontend/public

# 创建基础设施目录
mkdir -p infrastructure/{k8s,terraform,ansible}

# 创建文档目录
mkdir -p docs/{architecture,api,deployment,development}

# 创建脚本目录
mkdir -p scripts
```

### 步骤 2: 后端基础配置

#### 2.1 创建 requirements.txt

```txt
# FastAPI and server
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6

# Database
sqlalchemy[asyncio]==2.0.23
alembic==1.12.1
asyncpg==0.29.0
psycopg2-binary==2.9.9

# Cache and message queue
redis==5.0.1
celery==5.3.4

# Authentication and security
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-dotenv==1.0.0

# Configuration
pydantic==2.5.2
pydantic-settings==2.1.0

# Validation and utilities
email-validator==2.1.0
phonenumbers==8.13.26
python-dateutil==2.8.2

# Excel processing
openpyxl==3.1.2

# Logging and monitoring
structlog==23.2.0
prometheus-client==0.19.0

# Testing
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0
httpx==0.25.2
factory-boy==3.3.0
faker==20.1.0

# Development
black==23.11.0
isort==5.12.0
flake8==6.1.0
mypy==1.7.1
pre-commit==3.5.0

# Documentation
mkdocs==1.5.3
mkdocs-material==9.4.8
```

#### 2.2 创建配置文件 (app/config.py)

```python
"""
Application configuration using Pydantic Settings.
"""
from functools import lru_cache
from typing import List, Optional, Union
from pydantic import Field, validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Application
    app_name: str = Field(default="HR Salary Management System", alias="APP_NAME")
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")
    debug: bool = Field(default=False, alias="DEBUG")
    
    # Server
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")
    workers: int = Field(default=1, alias="WORKERS")
    
    # Security
    secret_key: str = Field(..., alias="SECRET_KEY")
    algorithm: str = Field(default="HS256", alias="ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(default=7, alias="REFRESH_TOKEN_EXPIRE_DAYS")
    
    # CORS
    allowed_hosts: List[str] = Field(default=["*"], alias="ALLOWED_HOSTS")
    cors_origins: List[str] = Field(default=["*"], alias="CORS_ORIGINS")
    
    # Database
    database_url: str = Field(..., alias="DATABASE_URL")
    database_echo: bool = Field(default=False, alias="DATABASE_ECHO")
    database_pool_size: int = Field(default=10, alias="DATABASE_POOL_SIZE")
    database_max_overflow: int = Field(default=20, alias="DATABASE_MAX_OVERFLOW")
    
    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    
    # Celery
    celery_broker_url: str = Field(..., alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(..., alias="CELERY_RESULT_BACKEND")
    
    # Logging
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_format: str = Field(default="json", alias="LOG_FORMAT")
    
    # Pagination
    default_page_size: int = Field(default=20, alias="DEFAULT_PAGE_SIZE")
    max_page_size: int = Field(default=100, alias="MAX_PAGE_SIZE")
    
    @validator("secret_key")
    def validate_secret_key(cls, v: str) -> str:
        if len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters")
        return v
    
    @validator("cors_origins", "allowed_hosts", pre=True)
    def parse_list(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            return [item.strip() for item in v.split(",")]
        return v


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
