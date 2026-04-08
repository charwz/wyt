# HR 薪资管理系统 - 运行指南

## 🚀 快速启动

### 方法一：一键启动脚本（推荐）

```bash
# 进入项目目录
cd new-hr-system

# 运行一键启动脚本
./scripts/quick_start.sh
```

这个脚本会自动完成：
1. ✅ 检查 Docker 环境
2. ✅ 生成密钥和配置文件
3. ✅ 构建 Docker 镜像
4. ✅ 启动 PostgreSQL 和 Redis
5. ✅ 运行数据库迁移
6. ✅ 启动后端服务
7. ✅ 健康检查

### 方法二：手动启动

如果你更喜欢手动控制每个步骤：

#### 1. 环境准备

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，设置必要的配置
# 特别注意：生成一个新的 SECRET_KEY
```

生成密钥：
```bash
openssl rand -hex 32
```

将生成的密钥粘贴到 `.env` 文件中：
```
SECRET_KEY=your-generated-key-here
```

#### 2. 启动基础设施

```bash
# 启动 PostgreSQL 和 Redis
docker-compose up -d db redis

# 等待数据库就绪（约10秒）
sleep 10
```

#### 3. 准备后端环境

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

#### 4. 运行数据库迁移

```bash
# 运行 Alembic 迁移
alembic upgrade head
```

#### 5. 启动后端服务

```bash
# 开发模式启动
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 📝 访问系统

启动成功后，你可以通过以下地址访问：

| 服务 | URL | 说明 |
|------|-----|------|
| API 文档 | http://localhost:8000/docs | Swagger UI 接口文档 |
| ReDoc | http://localhost:8000/redoc | ReDoc 接口文档 |
| 健康检查 | http://localhost:8000/health | 服务健康状态 |
| API 基础路径 | http://localhost:8000/api/v1 | API 端点基础路径 |

---

## 🔑 默认账户

系统初始化时创建以下默认账户：

| 角色 | 用户名 | 密码 | 权限 |
|------|--------|------|------|
| 管理员 | `admin` | `admin123` | 所有权限 |
| 测试用户 | `testuser` | `testpass123` | 普通用户权限 |

**⚠️ 安全提示**：生产环境请立即修改默认密码！

---

## 🧪 运行测试

### 运行所有测试

```bash
cd backend
pytest -v
```

### 运行特定测试

```bash
# 只运行个税计算测试
pytest tests/test_salary_calculation.py -v

# 只运行集成测试
pytest tests/test_integration.py -v

# 运行测试并生成覆盖率报告
pytest --cov=app --cov-report=html
```

---

## 🐛 常见问题

### 问题1：PostgreSQL 连接失败

**症状**：`psycopg2.OperationalError: could not connect to server`

**解决方案**：
```bash
# 检查 PostgreSQL 容器状态
docker-compose ps

# 查看 PostgreSQL 日志
docker-compose logs db

# 重启 PostgreSQL
docker-compose restart db
```

### 问题2：数据库迁移失败

**症状**：`alembic.util.exc.CommandError: Can't locate revision`

**解决方案**：
```bash
# 删除并重新创建迁移
cd backend
rm -rf alembic/versions/*
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

### 问题3：端口被占用

**症状**：`Address already in use`

**解决方案**：
```bash
# 查找占用 8000 端口的进程
lsof -i :8000

# 终止进程
kill -9 <PID>
```

### 问题4：权限错误

**症状**：`Permission denied`

**解决方案**：
```bash
# 修复脚本权限
chmod +x scripts/*.sh

# 修复 Docker 权限（如果需要）
sudo usermod -aG docker $USER
```

---

## 📚 更多信息

- [项目 README](../README.md)
- [API 文档](http://localhost:8000/docs)
- [开发指南](./docs/development/README.md)
- [部署指南](./docs/deployment/README.md)

---

## 🎉 恭喜！

你的 HR 薪资管理系统已经成功启动！

访问 http://localhost:8000/docs 开始探索 API 吧！ 🚀
