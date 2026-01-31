# GitHub 工作流程记录

**更新时间**: 2026-01-30

## 重要注意事项

### 默认分支命名
- 现代GitHub仓库默认分支名为 `main` 而不是 `master`
- 在推送时务必使用 `main` 分支
- 未来所有项目都应遵循此约定

### 仓库可见性
- 默认创建私有仓库 (`private`: true)
- 仅在明确要求时创建公共仓库 (`public`: true)
- 私有仓库更适合工作项目，保护源代码安全

### 工作流程步骤
1. 创建项目文件
2. 初始化本地Git仓库
3. 通过API创建远程GitHub仓库
4. 推送代码到 `main` 分支（而非 `master`）
5. 创建并推送版本标签

### 遇到的问题及解决方案
- **问题**: 远程仓库已存在初始提交，导致"unrelated histories"错误
- **解决方案**: 使用 `git push origin master:main --force` 将本地master分支强制推送到远程main分支

### 成功案例
- 项目: weather-card
- 描述: 一个简单的天气显示卡片应用
- 版本: v0.0.1
- 仓库: https://github.com/gboy1982002/weather-card
- 分支: main (默认)
- 标签: v0.0.1

## 未来工作流程优化
1. 总是假定默认分支为 `main`
2. 在创建仓库时考虑使用 `--initial-branch=main` 参数
3. 推送前确认目标分支名称