# GitHub 工作流程标准技能

## 概述
此技能定义了与GitHub协作的标准工作流程，包括仓库创建、分支管理、权限设置和最佳实践。

## 核心原则

### 1. 仓库可见性
- **默认设置**: 私有仓库 (`private`: true)
- **例外情况**: 仅在用户明确要求时创建公共仓库
- **理由**: 大多数工作项目需要保护源代码安全

### 2. 分支命名约定
- **默认分支**: 使用 `main` (而非 `master`)
- **原因**: 现代GitHub最佳实践
- **执行**: 所有推送和操作均针对 `main` 分支

### 3. 版本管理
- **标签命名**: 使用语义化版本 (如 v1.0.0)
- **标签描述**: 包含有意义的发布说明
- **推送时机**: 在代码推送后立即推送标签

## 工作流程步骤

### 创建新项目
1. 初始化本地项目文件
2. 使用GitHub API创建远程仓库（设置为私有）
3. 初始化本地Git仓库
4. 添加项目文件到本地仓库
5. 提交到本地 `main` 分支
6. 推送 `main` 分支到远程仓库
7. 创建版本标签并推送

### API调用模板
```bash
curl -X POST \
  -H "Authorization: Bearer $GITHUB_TOKEN" \
  -H "Accept: application/vnd.github.v3+json" \
  https://api.github.com/user/repos \
  -d '{
    "name": "repository-name",
    "description": "Repository description",
    "private": true,
    "auto_init": false
  }'
```

### Git操作模板
```bash
# 初始化并配置
git init
git config user.name "Author Name"
git config user.email "author@example.com"

# 使用main分支
git checkout -b main
git push -u origin main

# 创建和推送标签
git tag -a vX.Y.Z -m "Release version X.Y.Z"
git push origin vX.Y.Z
```

## 权限管理

### SSH密钥配置
1. 生成SSH密钥对
2. 将公钥添加到GitHub账户
3. 配置Git使用SSH协议
4. 验证连接成功

### 访问令牌配置
1. 创建Personal Access Token (PAT)
2. 设置适当权限（repo, workflow等）
3. 安全存储令牌（避免明文存储）
4. 配置Git凭证助手

## 常见陷阱及解决方案

### 1. 分支历史冲突
**场景**: 远程仓库已存在提交，与本地历史无关
**解决方案**: 
```bash
# 方法1: 强制推送本地分支到远程
git push origin master:main --force

# 方法2: 重置本地分支匹配远程
git fetch origin
git reset --hard origin/main
```

### 2. 权限不足
**场景**: API调用返回401错误
**解决方案**: 
- 检查令牌有效性
- 确认令牌具有足够权限
- 验证令牌未过期

### 3. 远程仓库不存在
**场景**: git push失败，提示仓库不存在
**解决方案**: 
- 先使用API创建远程仓库
- 或手动在GitHub网站创建
- 然后再进行推送

## 工具集成

### GitHub CLI配置
```bash
# 登录（使用令牌）
echo "$GITHUB_TOKEN" | gh auth login --with-token

# 设置默认仓库
gh repo set-default
```

### 自动化脚本
创建通用脚本来简化重复操作：
- 仓库创建脚本
- 版本发布脚本
- 分支管理脚本

## 文档和记录

### 项目文档
每个项目应包含：
- README.md - 项目说明和使用指南
- CONTRIBUTING.md - 贡献指南（如适用）
- LICENSE - 许可证信息（如需要）

### 工作记录
记录每次操作的重要信息：
- 仓库创建时间
- 访问权限配置
- 特殊配置说明
- 问题和解决方案

## 安全考虑

### 敏感信息保护
- 避免在代码中硬编码API密钥
- 使用环境变量或加密存储
- 定期轮换访问令牌
- 遵循最小权限原则

### 访问审计
- 定期审查SSH密钥
- 检查访问令牌有效期
- 监控异常访问活动

## 持续改进

### 反馈循环
- 记录每次操作的成功/失败情况
- 优化工作流程以减少常见错误
- 更新文档以反映最佳实践变化
- 分享经验教训给团队成员