# 高级 GitHub 工作流程

**更新时间**: 2026-01-30

## 概述

本文档记录了我们开发的高级GitHub工作流程，包括使用Capacitor进行跨平台移动开发和利用GitHub Actions进行CI/CD自动化。

## 核心技能

### 1. Next.js + Capacitor 工作流程

#### 项目创建步骤
1. 初始化Next.js项目
2. 安装Capacitor依赖
3. 配置Capacitor（注意webDir设置为"out"）
4. 添加Android平台
5. 构建项目（npm run build）
6. 同步到原生平台（npx cap sync）

#### 关键配置点
- Next.js配置: `output: 'export'` 以支持静态导出
- Capacitor配置: `webDir: "out"` 指向Next.js构建输出目录
- 正确设置Git忽略规则，避免提交不必要的构建产物

### 2. GitHub Actions 自动化

#### Android构建工作流
- 使用Ubuntu运行器环境
- 自动配置Java和Android SDK
- 构建APK和App Bundle
- 自动上传构建产物

#### 工作流文件位置
`.github/workflows/android.yml`

## 实际应用案例

### 闹钟应用项目
- 项目名称: `nextjs-capacitor-clock-app`
- 技术栈: Next.js, React, Capacitor
- 功能: 实时时钟和闹钟管理
- 平台: Web + Android
- CI/CD: GitHub Actions自动构建Android包

## 经验总结

### 成功要素
1. 正确的项目结构设置
2. 适当的构建配置
3. 完善的CI/CD流程
4. 详细的文档记录

### 问题解决
- 解决了Next.js输出目录与Capacitor配置的兼容性问题
- 处理了分支历史冲突的情况
- 配置了安全的GitHub访问方式

## 技能扩展

这些经验已被整理为标准化技能文档，存储在 `~/projects/skills/` 目录中，包括：

- `github_nextjs_capacitor_android.md` - Next.js + Capacitor Android构建技能
- `github_workflow_standard.md` - GitHub工作流程标准技能
- `SKILLS_INDEX.md` - 技能索引文件

这些技能文档可用于指导未来的类似项目，确保一致性和效率。