# GitHub 仓库创建与代码上传指南

## 步骤 1：在 GitHub 上创建仓库

1. 登录 GitHub 账号
2. 点击右上角的 "+" 图标，选择 "New repository"
3. 填写仓库信息：
   - Repository name: `wyt` (或其他名称)
   - Description: `HR薪资管理系统 - 包含人员花名册、社保管理、公积金管理、考勤管理和薪资管理`
   - 选择 "Public" 或 "Private"
   - 不要勾选 "Initialize this repository with a README"
   - 点击 "Create repository"

## 步骤 2：生成 GitHub 个人访问令牌 (PAT)

由于 GitHub 不再支持密码认证，需要使用个人访问令牌：

1. 点击右上角头像，选择 "Settings"
2. 左侧菜单选择 "Developer settings"
3. 选择 "Personal access tokens" -> "Tokens (classic)"
4. 点击 "Generate new token" -> "Generate new token (classic)"
5. 填写 Note（例如 "HR System Push"）
6. 选择 Expiration（建议选择 "No expiration"）
7. 勾选权限：至少需要 "repo" 权限
8. 点击 "Generate token"
9. **重要**：复制生成的令牌，这是你唯一一次看到它的机会

## 步骤 3：配置 Git 认证

在终端中执行以下命令，使用你的 GitHub 用户名和个人访问令牌：

```bash
# 方式 1：使用 HTTPS URL 包含令牌
git remote set-url origin https://YOUR_USERNAME:YOUR_TOKEN@github.com/charwz/wyt.git

# 方式 2：使用 git credential 助手
git config --global credential.helper store
git push origin main
# 当提示输入用户名时，输入你的 GitHub 用户名
# 当提示输入密码时，粘贴你的个人访问令牌
```

## 步骤 4：推送代码

```bash
# 确保所有更改已提交
git add .
git commit -m "完成HR薪资管理系统开发"

# 推送代码到 GitHub
git push origin main
```

## 步骤 5：验证上传

1. 打开 GitHub 仓库页面：https://github.com/charwz/wyt
2. 确认代码已成功上传
3. 检查文件结构是否完整

## 项目结构

```
hr-system/
├── backend/
│   ├── main.py          # FastAPI 后端主文件
│   ├── models.py        # 数据库模型
│   └── requirements.txt # 依赖项
├── frontend/
│   ├── index.html       # 主页面
│   └── components/      # Vue 组件
└── README.md            # 项目说明
```

## 常见问题

### 推送失败：认证错误
- 确保使用正确的个人访问令牌
- 确保令牌具有足够的权限
- 检查远程仓库 URL 是否正确

### 推送失败：仓库不存在
- 确保已在 GitHub 上创建了仓库
- 检查远程仓库 URL 是否正确

### 推送失败：分支不存在
- 确保本地有 main 分支
- 执行 `git checkout main` 切换到主分支

## 后续步骤

1. 在 GitHub 仓库页面添加 README.md 文件，描述项目功能
2. 考虑添加 .gitignore 文件，排除不必要的文件
3. 配置 GitHub Actions 进行 CI/CD
4. 邀请团队成员协作

---

**注意**：个人访问令牌相当于密码，请妥善保管，不要分享给他人。