# GitHub Next.js + Capacitor Android 构建技能

## 概述
此技能涵盖了使用Next.js和Capacitor构建跨平台移动应用，并利用GitHub Actions进行CI/CD的完整流程。

## 核心技术栈
- **Next.js**: React框架，用于构建现代化Web应用
- **Capacitor**: 跨平台原生运行时，将Web应用转换为原生移动应用
- **GitHub Actions**: CI/CD自动化工具，用于构建Android应用

## 工作流程

### 1. 项目初始化
1. 创建Next.js项目
2. 安装Capacitor依赖
3. 初始化Capacitor配置
4. 添加Android平台支持

### 2. 配置要点
- 修改capacitor.config.json中的webDir为"out"（Next.js导出目录）
- 正确设置Android原生项目路径
- 确保构建脚本顺序正确

### 3. 构建流程
1. 运行 `npm run build` (构建Next.js应用)
2. 运行 `npx cap sync` (同步到原生平台)
3. 使用Gradle构建Android应用

### 4. GitHub Actions配置
- 使用ubuntu-latest运行器
- 配置Java和Android SDK环境
- 自动构建APK和App Bundle
- 上传构建产物作为artifact

## 关键经验

### 分支管理
- 使用 `main` 作为默认分支（而非 `master`）
- 确保本地分支与远程分支正确关联

### 仓库设置
- 默认创建私有仓库，仅在明确要求时创建公共仓库
- 仓库描述应清晰说明项目目的

### 构建优化
- Next.js使用 `output: 'export'` 确保静态导出
- Capacitor的webDir应指向Next.js的输出目录(`out`)
- 合理配置.gitignore排除不必要的文件

## 模板文件

### GitHub Actions工作流 (.github/workflows/android.yml)
```yaml
name: Build Android App

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v4

    - name: Setup Node.js
      uses: actions/setup-node@v4
      with:
        node-version: '18'

    - name: Install dependencies
      run: npm ci

    - name: Build Next.js app
      run: npm run build

    - name: Install Capacitor dependencies
      run: npx cap add android

    - name: Sync Capacitor project
      run: npx cap sync

    - name: Setup Java
      uses: actions/setup-java@v4
      with:
        distribution: 'temurin'
        java-version: '11'

    - name: Setup Android SDK
      uses: android-actions/setup-android@v3

    - name: Build Android App Bundle
      run: |
        cd android
        chmod +x gradlew
        ./gradlew bundleRelease --no-daemon

    - name: Build Android APK
      run: |
        cd android
        ./gradlew assembleRelease --no-daemon

    - name: Upload APK
      uses: actions/upload-artifact@v4
      with:
        name: android-apk
        path: android/app/build/outputs/apk/release/app-release.apk

    - name: Upload App Bundle
      uses: actions/upload-artifact@v4
      with:
        name: android-bundle
        path: android/app/build/outputs/bundle/release/app-release.aab
```

### Next.js配置 (next.config.js)
```javascript
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  output: 'export', // 确保应用可以作为静态文件服务于Capacitor
};

module.exports = nextConfig;
```

## 常见问题及解决方案

### 1. 同步错误
**问题**: `[error] Could not find the web assets directory: ./www.`
**解决方案**: 确保Next.js应用已构建，并在capacitor.config.json中正确设置webDir

### 2. 分支历史冲突
**问题**: `fatal: refusing to merge unrelated histories`
**解决方案**: 使用 `git push origin master:main --force` 强制推送

### 3. GitHub Actions构建失败 - Next.js废弃命令
**问题**: "Build Next.js app"步骤失败
**原因**: package.json中的build脚本使用了已被废弃的`next export`命令
**解决方案**: 
- 修改package.json中的build脚本，从"next build && next export"改为"next build"
- 原因：当next.config.js配置了output: 'export'时，next export命令已被废弃
- 示例修复：
  ```json
  {
    "scripts": {
      "build": "next build"
    }
  }
  ```

### 4. Android平台重复添加错误
**问题**: `Error: android platform already exists. To re-add this platform, first remove ./android`
**解决方案**: 
- 在工作流中检查Android目录是否存在，如果存在则跳过添加步骤
- 示例修复：
  ```yaml
  - name: Add Android platform
    run: |
      if [ ! -d "android" ]; then
        npx cap add android
      else
        echo "Android platform already exists, skipping add"
      fi
  ```

### 5. Java版本不兼容错误
**问题**: `This tool requires JDK 17 or later. Your version was detected as 11.0.29`
**解决方案**: 
- 将工作流中的Java版本从11升级到17
- 示例修复：
  ```yaml
  - name: Setup Java
    uses: actions/setup-java@v4
    with:
      distribution: 'temurin'
      java-version: '17'
  ```

### 6. 输出路径错误
**问题**: 构建成功但无法找到输出文件
**原因**: 构建成功但检查输出路径时失败
**解决方案**: 
- 使用灵活的路径检查方式，提供备选路径
- 示例修复：
  ```yaml
  - name: Check outputs
    run: |
      ls -la android/app/build/outputs/bundle/release/ || ls -la android/app/build/outputs/bundle/
      ls -la android/app/build/outputs/apk/release/ || ls -la android/app/build/outputs/apk/
  ```

### 7. 构建产物上传路径错误
**问题**: 构建成功但无法找到或上传APK/AAB文件
**原因**: 假设文件在特定路径下，但构建系统可能在不同位置生成文件
**解决方案**:
- 使用find命令搜索实际生成的文件
- 更新上传路径使用通配符
- 示例修复：
  ```yaml
  - name: Build Android App Bundle
    run: |
      cd android
      ./gradlew bundleRelease --no-daemon --stacktrace
      find android/app/build/outputs -name "*.aab" -type f || echo "No .aab files found"
  
  - name: Build Android APK
    run: |
      cd android
      ./gradlew assembleRelease --no-daemon --stacktrace
      find android/app/build/outputs -name "*.apk" -type f || echo "No .apk files found"
  
  - name: Upload APK
    uses: actions/upload-artifact@v4
    with:
      name: android-apk
      path: android/app/build/outputs/**/*.apk
  
  - name: Upload App Bundle
    uses: actions/upload-artifact@v4
    with:
      name: android-bundle
      path: android/app/build/outputs/**/*.aab
  ```

## 最佳实践
1. 始终使用私有仓库作为默认设置
2. 确保main为默认分支
3. 为每次发布创建版本标签
4. 合理配置GitHub Actions缓存以提高构建速度
5. 在提交前验证所有文件路径和配置
6. GitHub Secrets应在GitHub UI中手动设置以确保安全
7. 定期轮换敏感凭证以提高安全性

## GitHub Secrets设置指南

### 手动设置步骤：
1. 在GitHub仓库页面点击"Settings"标签
2. 在左侧边栏选择"Secrets and variables" → "Actions"
3. 点击"New repository secret"
4. 输入以下密钥名称和对应的值：
   - `ANDROID_KEYSTORE_BASE64`: Base64编码的密钥库文件内容
   - `ANDROID_KEYSTORE_PASSWORD`: 密钥库密码
   - `ANDROID_KEY_ALIAS`: 密钥别名
   - `ANDROID_KEY_PASSWORD`: 密钥密码
5. 点击"Add secret"完成设置

### 获取密钥库的Base64编码：
```bash
# Linux/macOS (确保输出为单行，不含特殊字符)
base64 -i your-keystore-file.jks | tr -d '\n\r'

# Windows (PowerShell)
[Convert]::ToBase64String([IO.File]::ReadAllBytes("your-keystore-file.jks"))
```

**重要**: 确保复制的Base64字符串是纯文本，不包含任何shell提示符字符（如%，$等）。

### 安全注意事项：
- 密钥库文件绝对不能提交到代码库
- 密钥库密码和密钥密码应足够复杂
- 定期轮换密钥库以增强安全性
- 仅向需要访问的人员授予相应权限

## 构建行为说明

### 未配置签名secrets时
- 工作流会构建unsigned（未签名）的APK和AAB文件
- 适用于测试和开发阶段

### 配置了签名secrets时
- 工作流会使用提供的密钥库信息签署APK和AAB文件
- 生成的文件可用于在Google Play商店发布

## 工作流特性

### 条件执行
- 签名过程仅在推送至main分支时执行
- 当secrets存在时自动启用签名功能
- 当secrets不存在时构建未签名版本
- 使用`base64 -di`命令确保即使Base64字符串包含格式字符也能正确解码