# HR 薪资管理系统 - 长期重构计划

## 🎯 重构目标

将现有的单体应用重构为生产级别的企业级应用，实现：
- 高可维护性：分层架构，清晰的职责分离
- 高安全性：完整的安全机制和审计
- 高性能：缓存、分页、异步处理
- 高可用性：容器化部署、监控告警
- 高质量：完整的测试覆盖

## 📅 重构路线图

### 第一阶段：架构设计与基础搭建（2周）
- [x] 重构架构设计文档
- [ ] 新项目结构搭建
- [ ] 配置管理和环境变量
- [ ] 数据库迁移工具（Alembic）

### 第二阶段：后端重构（4周）
- [ ] 分层架构实现
  - API Layer（Controller）
  - Service Layer（Business Logic）
  - Repository Layer（Data Access）
  - Model Layer（Data Model）
- [ ] 认证授权模块重构
- [ ] 业务模块重构（员工、薪资、考勤等）
- [ ] 数据校验和异常处理

### 第三阶段：测试覆盖（2周）
- [ ] 单元测试（pytest）
- [ ] 集成测试
- [ ] API 测试
- [ ] 测试覆盖率报告

### 第四阶段：前端重构（3周）
- [ ] Vue 3 + TypeScript + Vite 工程化
- [ ] 组件库选择（Element Plus）
- [ ] 状态管理（Pinia）
- [ ] 路由管理（Vue Router）
- [ ] API 客户端（axios + 封装）

### 第五阶段：部署和运维（2周）
- [ ] Docker 容器化
- [ ] Docker Compose 本地编排
- [ ] Kubernetes 生产编排
- [ ] CI/CD 流水线（GitHub Actions）
- [ ] 监控和日志（Prometheus + Grafana + Loki）

### 第六阶段：性能优化（1周）
- [ ] Redis 缓存
- [ ] 数据库查询优化
- [ ] 异步任务（Celery）
- [ ] 前端性能优化

## 🏗️ 目标架构设计

### 后端架构（Clean Architecture）

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI 应用入口
│   ├── config.py               # 配置管理
│   ├── dependencies.py         # 依赖注入
│   ├── core/                   # 核心模块
│   │   ├── __init__.py
│   │   ├── security.py         # 安全工具
│   │   ├── jwt.py              # JWT 处理
│   │   ├── exceptions.py       # 自定义异常
│   │   └── logging.py          # 日志配置
│   ├── api/                    # API 层 (Controller)
│   │   ├── __init__.py
│   │   ├── v1/                 # API 版本 1
│   │   │   ├── __init__.py
│   │   │   ├── auth.py         # 认证相关
│   │   │   ├── employees.py    # 员工管理
│   │   │   ├── salaries.py     # 薪资管理
│   │   │   ├── attendance.py   # 考勤管理
│   │   │   ├── social.py       # 社保管理
│   │   │   ├── housing.py      # 公积金管理
│   │   │   └── dashboard.py    # 仪表盘统计
│   │   └── deps.py             # API 依赖
│   ├── services/               # 服务层 (Business Logic)
│   │   ├── __init__.py
│   │   ├── base.py             # 基础服务类
│   │   ├── auth_service.py     # 认证服务
│   │   ├── employee_service.py # 员工服务
│   │   ├── salary_service.py   # 薪资服务
│   │   ├── attendance_service.py
│   │   ├── social_service.py
│   │   ├── housing_service.py
│   │   └── calculation_service.py  # 计算服务（个税等）
│   ├── repositories/           # 数据访问层 (Repository)
│   │   ├── __init__.py
│   │   ├── base.py             # 基础仓库类
│   │   ├── employee_repo.py
│   │   ├── salary_repo.py
│   │   ├── attendance_repo.py
│   │   ├── social_repo.py
│   │   ├── housing_repo.py
│   │   └── user_repo.py
│   ├── models/                 # ORM 模型层 (Model)
│   │   ├── __init__.py
│   │   ├── base.py             # 基础模型类
│   │   ├── employee.py
│   │   ├── salary.py
│   │   ├── attendance.py
│   │   ├── social.py
│   │   ├── housing.py
│   │   └── user.py
│   ├── schemas/                # Pydantic 模型 (DTO)
│   │   ├── __init__.py
│   │   ├── base.py             # 基础 Schema
│   │   ├── auth.py
│   │   ├── employee.py
│   │   ├── salary.py
│   │   ├── attendance.py
│   │   ├── social.py
│   │   ├── housing.py
│   │   └── common.py           # 通用 Schema（分页等）
│   └── db/                     # 数据库相关
│       ├── __init__.py
│       ├── session.py          # 数据库会话管理
│       └── init_db.py          # 数据库初始化
├── alembic/                    # 数据库迁移
│   ├── versions/
│   ├── env.py
│   └── alembic.ini
├── tests/                      # 测试目录
│   ├── __init__.py
│   ├── conftest.py             # pytest 配置
│   ├── unit/                   # 单元测试
│   │   ├── test_services/
│   │   ├── test_repositories/
│   │   └── test_utils/
│   ├── integration/            # 集成测试
│   │   ├── test_api/
│   │   └── test_db/
│   └── e2e/                    # 端到端测试
├── scripts/                    # 脚本工具
│   ├── init_data.py            # 初始化数据
│   └── backup_db.py            # 数据库备份
├── logs/                       # 日志目录
├── docs/                       # 文档目录
│   ├── api.md                  # API 文档
│   ├── deployment.md           # 部署文档
│   └── architecture.md         # 架构文档
├── Dockerfile
├── docker-compose.yml
├── .env.example                # 环境变量示例
├── .gitignore
├── pytest.ini                # pytest 配置
└── requirements.txt
```

### 前端架构

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── main.ts                 # 应用入口
│   ├── App.vue                 # 根组件
│   ├── router/                 # 路由配置
│   │   ├── index.ts
│   │   └── routes.ts
│   ├── stores/                 # Pinia 状态管理
│   │   ├── index.ts
│   │   ├── auth.ts
│   │   ├── employee.ts
│   │   ├── salary.ts
│   │   └── ...
│   ├── api/                    # API 客户端
│   │   ├── index.ts           # axios 实例
│   │   ├── auth.ts
│   │   ├── employee.ts
│   │   ├── salary.ts
│   │   └── ...
│   ├── types/                  # TypeScript 类型定义
│   │   ├── index.ts
│   │   ├── auth.ts
│   │   ├── employee.ts
│   │   ├── salary.ts
│   │   └── ...
│   ├── components/             # 公共组件
│   │   ├── common/            # 通用组件
│   │   │   ├── AppHeader.vue
│   │   │   ├── AppSidebar.vue
│   │   │   ├── DataTable.vue
│   │   │   ├── Pagination.vue
│   │   │   └── ...
│   │   ├── forms/             # 表单组件
│   │   │   ├── EmployeeForm.vue
│   │   │   ├── SalaryForm.vue
│   │   │   └── ...
│   │   └── charts/            # 图表组件
│   │       └── DashboardCharts.vue
│   ├── views/                  # 页面视图
│   │   ├── LoginView.vue
│   │   ├── DashboardView.vue
│   │   ├── employee/
│   │   │   ├── EmployeeList.vue
│   │   │   └── EmployeeDetail.vue
│   │   ├── salary/
│   │   │   ├── SalaryList.vue
│   │   │   └── SalaryDetail.vue
│   │   └── ...
│   ├── composables/            # 组合式函数
│   │   ├── useAuth.ts
│   │   ├── useTable.ts
│   │   └── useForm.ts
│   ├── utils/                  # 工具函数
│   │   ├── index.ts
│   │   ├── format.ts
│   │   ├── validate.ts
│   │   └── storage.ts
│   ├── styles/                 # 样式文件
│   │   ├── index.scss
│   │   ├── variables.scss
│   │   └── mixins.scss
│   └── directives/             # 自定义指令
│       └── index.ts
├── tests/                      # 测试文件
│   ├── unit/
│   └── e2e/
├── .env                        # 环境变量
├── .env.development
├── .env.production
├── index.html
├── vite.config.ts             # Vite 配置
├── tsconfig.json              # TypeScript 配置
├── package.json
└── eslint.config.js           # ESLint 配置
```

## 🛠️ 技术栈选型

### 后端技术栈

| 组件 | 技术 | 说明 |
|-----|------|------|
| Web 框架 | FastAPI | 高性能异步 Web 框架 |
| ORM | SQLAlchemy 2.0 | 数据库 ORM |
| 数据库 | PostgreSQL | 主数据库（生产）|
| 缓存 | Redis | 数据缓存和会话存储 |
| 任务队列 | Celery + Redis | 异步任务处理 |
| 认证 | JWT (python-jose) | Token 认证 |
| 密码加密 | bcrypt | 密码哈希 |
| 配置管理 | Pydantic Settings | 环境变量管理 |
| 数据库迁移 | Alembic | 数据库版本管理 |
| 测试 | pytest | 单元测试和集成测试 |
| 文档 | FastAPI 自动生成 | OpenAPI/Swagger |

### 前端技术栈

| 组件 | 技术 | 说明 |
|-----|------|------|
| 框架 | Vue 3 | 渐进式 JavaScript 框架 |
| 语言 | TypeScript | 类型安全的 JavaScript |
| 构建工具 | Vite | 下一代前端构建工具 |
| UI 组件库 | Element Plus | Vue 3 组件库 |
| 状态管理 | Pinia | Vue 官方状态管理 |
| 路由 | Vue Router 4 | 单页应用路由 |
| HTTP 客户端 | Axios | HTTP 请求库 |
| 图表 | ECharts | 数据可视化 |
| 样式 | SCSS | CSS 预处理器 |
| 代码规范 | ESLint + Prettier | 代码检查 |
| 测试 | Vitest | 单元测试 |
| 图标 | Element Plus Icons | 图标库 |

### DevOps 技术栈

| 组件 | 技术 | 说明 |
|-----|------|------|
| 容器化 | Docker | 应用容器化 |
| 编排 | Docker Compose / Kubernetes | 容器编排 |
| CI/CD | GitHub Actions | 持续集成/部署 |
| 监控 | Prometheus + Grafana | 系统监控和可视化 |
| 日志 | Loki + Grafana | 日志收集和分析 |
| 反向代理 | Nginx | 负载均衡和静态资源服务 |
| 代码质量 | SonarQube | 代码质量分析 |

## 📋 详细实施计划

详见各阶段详细文档：
- [Phase 1: 架构设计与基础搭建](./docs/phase1-architecture.md)
- [Phase 2: 后端重构](./docs/phase2-backend.md)
- [Phase 3: 测试覆盖](./docs/phase3-testing.md)
- [Phase 4: 前端重构](./docs/phase4-frontend.md)
- [Phase 5: 部署与运维](./docs/phase5-deployment.md)
- [Phase 6: 性能优化](./docs/phase6-performance.md)

## 🎬 开始重构

首先进入第一阶段：架构设计与基础搭建。
