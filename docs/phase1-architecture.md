# Phase 1: 架构设计与基础搭建

## 🎯 目标

建立新的项目架构，搭建基础环境，确保后续开发有清晰的结构和标准。

## 📁 新的项目结构

```
hr-system/
├── .github/
│   └── workflows/              # GitHub Actions CI/CD
│       ├── backend-ci.yml
│       ├── frontend-ci.yml
│       └── deploy.yml
├── backend/                    # 后端项目
│   ├── alembic/                # 数据库迁移
│   │   ├── versions/
│   │   ├── env.py
│   │   └── alembic.ini
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # FastAPI 入口
│   │   ├── config.py          # 配置管理
│   │   ├── dependencies.py    # 依赖注入
│   │   ├── core/              # 核心模块
│   │   │   ├── __init__.py
│   │   │   ├── security.py    # 安全工具
│   │   │   ├── jwt.py         # JWT 处理
│   │   │   ├── exceptions.py  # 自定义异常
│   │   │   ├── logging.py     # 日志配置
│   │   │   ├── events.py      # 生命周期事件
│   │   │   └── middleware.py  # 中间件
│   │   ├── api/               # API 层
│   │   │   ├── __init__.py
│   │   │   ├── deps.py        # API 依赖
│   │   │   └── v1/            # API v1
│   │   │       ├── __init__.py
│   │   │       ├── auth.py
│   │   │       ├── users.py
│   │   │       ├── employees.py
│   │   │       ├── salaries.py
│   │   │       ├── attendance.py
│   │   │       ├── social.py
│   │   │       ├── housing.py
│   │   │       ├── dashboard.py
│   │   │       └── __init__.py
│   │   ├── services/          # 服务层
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── auth_service.py
│   │   │   ├── user_service.py
│   │   │   ├── employee_service.py
│   │   │   ├── salary_service.py
│   │   │   ├── attendance_service.py
│   │   │   ├── social_service.py
│   │   │   ├── housing_service.py
│   │   │   └── calculation_service.py
│   │   ├── repositories/      # 数据访问层
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── user_repo.py
│   │   │   ├── employee_repo.py
│   │   │   ├── salary_repo.py
│   │   │   ├── attendance_repo.py
│   │   │   ├── social_repo.py
│   │   │   └── housing_repo.py
│   │   ├── models/            # ORM 模型
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── user.py
│   │   │   ├── employee.py
│   │   │   ├── salary.py
│   │   │   ├── attendance.py
│   │   │   ├── social.py
│   │   │   ├── housing.py
│   │   │   └── associations.py
│   │   ├── schemas/           # Pydantic 模型
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── auth.py
│   │   │   ├── user.py
│   │   │   ├── employee.py
│   │   │   ├── salary.py
│   │   │   ├── attendance.py
│   │   │   ├── social.py
│   │   │   ├── housing.py
│   │   │   └── dashboard.py
│   │   └── db/                # 数据库相关
│   │       ├── __init__.py
│   │       ├── session.py
│   │       └── init_db.py
│   ├── tests/                 # 测试目录
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── unit/              # 单元测试
│   │   │   ├── test_services/
│   │   │   ├── test_repositories/
│   │   │   └── test_utils/
│   │   ├── integration/       # 集成测试
│   │   │   ├── test_api/
│   │   │   └── test_db/
│   │   └── e2e/               # 端到端测试
│   ├── scripts/               # 脚本工具
│   │   ├── init_data.py
│   │   ├── backup_db.py
│   │   └── generate_key.py
│   ├── logs/                  # 日志目录
│   ├── docs/                  # 文档目录
│   ├── Dockerfile
│   ├── docker-compose.yml
│   ├── .dockerignore
│   ├── pytest.ini
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── .env.example
├── frontend/                  # 前端项目
│   ├── public/
│   ├── src/
│   │   ├── main.ts
│   │   ├── App.vue
│   │   ├── router/
│   │   ├── stores/
│   │   ├── api/
│   │   ├── types/
│   │   ├── components/
│   │   ├── views/
│   │   ├── composables/
│   │   ├── utils/
│   │   ├── styles/
│   │   └── directives/
│   ├── tests/
│   ├── .env
│   ├── .env.development
│   ├── .env.production
│   ├── index.html
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── package.json
│   ├── eslint.config.js
│   └── Dockerfile
├── infrastructure/              # 基础设施
│   ├── k8s/                   # Kubernetes 配置
│   ├── terraform/             # 基础设施即代码
│   └── ansible/               # 自动化部署
├── docs/                      # 项目文档
│   ├── architecture/          # 架构文档
│   ├── api/                   # API 文档
│   ├── deployment/          # 部署文档
│   └── development/           # 开发文档
├── scripts/                   # 根目录脚本
│   ├── setup.sh             # 项目初始化
│   ├── dev-start.sh         # 开发环境启动
│   └── production-deploy.sh # 生产部署
├── Makefile                 # 常用命令
├── LICENSE
├── README.md
└── .gitignore
```

## 🛠️ 技术栈详细选型

### 后端技术栈

| 组件 | 技术 | 版本 | 说明 |
|-----|------|------|------|
| Web 框架 | FastAPI | ^0.104 | 高性能异步框架 |
| ORM | SQLAlchemy | ^2.0 | 数据库 ORM |
| 数据库 | PostgreSQL | 15+ | 生产数据库 |
| 缓存 | Redis | 7+ | 数据缓存和消息队列 |
| 任务队列 | Celery | ^5.3 | 异步任务处理 |
| 认证 | python-jose | ^3.3 | JWT 处理 |
| 密码加密 | bcrypt | ^4.1 | 密码哈希 |
| 配置管理 | pydantic-settings | ^2.1 | 环境变量管理 |
| 数据库迁移 | Alembic | ^1.12 | 数据库版本管理 |
| 测试 | pytest | ^7.4 | 单元测试和集成测试 |
| 测试覆盖 | pytest-cov | ^4.1 | 覆盖率报告 |
| 文档 | FastAPI 自动生成 | - | OpenAPI/Swagger |
| 日志 | structlog | ^23.2 | 结构化日志 |
| 监控 | prometheus-client | ^0.19 | 指标收集 |

### 前端技术栈

| 组件 | 技术 | 版本 | 说明 |
|-----|------|------|------|
| 框架 | Vue | ^3.3 | 渐进式 JS 框架 |
| 语言 | TypeScript | ^5.2 | 类型安全 |
| 构建工具 | Vite | ^5.0 | 下一代构建工具 |
| UI 组件库 | Element Plus | ^2.4 | Vue 3 组件库 |
| 状态管理 | Pinia | ^2.1 | 官方状态管理 |
| 路由 | Vue Router | ^4.2 | 单页应用路由 |
| HTTP 客户端 | Axios | ^1.6 | HTTP 请求库 |
| 图表 | ECharts | ^5.4 | 数据可视化 |
| 样式 | SCSS | - | CSS 预处理器 |
| 代码规范 | ESLint + Prettier | ^8.0 | 代码检查 |
| 测试 | Vitest | ^1.0 | 单元测试 |
| 图标 | Element Plus Icons | - | 图标库 |

### DevOps 技术栈

| 组件 | 技术 | 版本 | 说明 |
|-----|------|------|------|
| 容器化 | Docker | 24+ | 应用容器化 |
| 编排 | Docker Compose | 2.2+ | 本地编排 |
| 编排 | Kubernetes | 1.28+ | 生产编排 |
| CI/CD | GitHub Actions | - | 持续集成/部署 |
| 监控 | Prometheus | 2.4+ | 指标收集 |
| 可视化 | Grafana | 10+ | 监控可视化 |
| 日志 | Loki | 2.9+ | 日志收集 |
| 反向代理 | Nginx | 1.24+ | 负载均衡 |
| 网关 | Kong / Nginx | - | API 网关 |

## 🚀 开始重构

详见各阶段实施文档：
- [Phase 1: 架构设计与基础搭建](./phase1-architecture-implementation.md)
- [Phase 2: 后端重构](./phase2-backend.md)
- [Phase 3: 测试覆盖](./phase3-testing.md)
- [Phase 4: 前端重构](./phase4-frontend.md)
- [Phase 5: 部署与运维](./phase5-deployment.md)
- [Phase 6: 性能优化](./phase6-performance.md)
