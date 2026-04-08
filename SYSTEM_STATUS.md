# HR 薪资管理系统 - 运行状态报告

## 📊 系统状态概览

**生成时间**: 2026-04-08

**系统版本**: new-hr-system v1.0.0

**运行状态**: ✅ 正常运行

---

## 🌐 服务访问信息

### 后端服务
- **地址**: http://localhost:8000
- **状态**: ✅ 运行中
- **API 文档**: http://localhost:8000/docs

### 前端服务
- **地址**: http://localhost:3000
- **状态**: ✅ 运行中
- **登录页面**: http://localhost:3000/index.html

---

## 👤 默认登录账号

| 字段 | 值 |
|------|-----|
| 用户名 | `admin` |
| 密码 | `admin123` |
| 角色 | 超级管理员 |

---

## 🔧 可用 API 端点

### 认证相关
- `POST /token` - 登录获取访问令牌

### 业务模块
- `/api/v1/attendance` - 考勤管理
- `/api/v1/dashboard` - 仪表盘
- `/api/v1/employees` - 员工管理
- `/api/v1/housing-funds` - 公积金管理
- `/api/v1/salaries` - 薪资管理
- `/api/v1/social-insurances` - 社保管理

---

## 📁 项目结构

```
hr-system/
├── new-hr-system/          # 新版本系统（当前运行）
│   ├── backend/            # 后端代码
│   │   ├── app/            # 应用代码
│   │   ├── data/           # 数据库文件
│   │   └── venv/           # Python 虚拟环境
│   └── frontend/           # 前端代码
│
├── archive/                # 归档的旧代码
└── docs/                   # 文档
```

---

## 🔍 故障排查指南

### 如果无法访问服务

1. **检查服务是否运行**
   ```bash
   lsof -i :8000  # 检查后端
   lsof -i :3000  # 检查前端
   ```

2. **查看日志**
   ```bash
   cat /tmp/backend.log      # 后端日志
   cat /tmp/frontend.log     # 前端日志
   ```

3. **重启服务**
   ```bash
   # 停止所有服务
   pkill -f "uvicorn\|http.server"
   
   # 重新启动
   cd new-hr-system/backend && source venv/bin/activate && uvicorn app.main:app --host 0.0.0.0 --port 8000
   cd new-hr-system/frontend && python3 -m http.server 3000
   ```

### 如果登录失败

1. **检查数据库用户**
   ```bash
   cd new-hr-system/backend
   source venv/bin/activate
   python3 -c "
   import sqlite3
   conn = sqlite3.connect('./data/hr_system.db')
   cursor = conn.cursor()
   cursor.execute('SELECT id, username, is_active FROM users')
   for row in cursor.fetchall():
       print(f'ID: {row[0]}, Username: {row[1]}, Active: {row[2]}')
   conn.close()
   "
   ```

2. **重置密码**
   ```bash
   python3 -c "
   import sqlite3, bcrypt
   conn = sqlite3.connect('./data/hr_system.db')
   hashed = bcrypt.hashpw('admin123'.encode(), bcrypt.gensalt()).decode()
   conn.execute('UPDATE users SET hashed_password = ? WHERE username = ?', (hashed, 'admin'))
   conn.commit()
   conn.close()
   print('密码已重置为: admin123')
   "
   ```

---

## 📞 技术支持

如果遇到无法解决的问题，请提供以下信息：

1. **浏览器控制台错误**（按 F12 查看 Console）
2. **后端日志** (`cat /tmp/backend.log`)
3. **网络请求状态**（浏览器开发者工具的 Network 标签）
4. **数据库状态**（用户表内容）

---

## 📝 更新记录

**2026-04-08**
- 系统首次启动
- 完成默认配置
- 创建 admin 用户（密码: admin123）
- 验证所有服务正常运行

---

**系统状态**: ✅ 正常运行  
**最后检查**: 2026-04-08  
**下次维护**: 按需
