# GitHub 工作流程标准

**更新时间**: 2026-01-30

## 仓库创建标准

### 默认设置
- **分支命名**: 使用 `main` 作为默认分支（不再使用 `master`）
- **仓库类型**: 默认创建私有仓库 (`private`: true)
- **仓库描述**: 提供有意义的描述信息
- **初始化**: 通常不使用 `auto_init`，由本地初始化后推送

### 创建流程
1. 使用GitHub API创建仓库（设置为私有）
2. 初始化本地仓库
3. 添加项目文件
4. 提交到本地 `main` 分支
5. 推送到远程 `main` 分支
6. 创建版本标签

## API 调用示例

```bash
# 创建私有仓库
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

## Git 操作标准

```bash
# 确保使用 main 分支
git checkout -b main
git push -u origin main

# 创建版本标签
git tag -a vX.Y.Z -m "Release version X.Y.Z"
git push origin vX.Y.Z
```

## 仓库可见性规则

- **私有仓库**: 默认选项，适用于工作项目
- **公共仓库**: 仅在用户明确要求时使用
- **切换可见性**: 如需公开私有仓库，需用户明确指令

## GitHub Actions工作流程最佳实践

### 1. 错误处理和调试
- 添加调试步骤来检查文件和目录的存在性
- 使用灵活的路径检查，例如：
  ```yaml
  - name: Check outputs
    run: |
      ls -la android/app/build/outputs/bundle/release/ || ls -la android/app/build/outputs/bundle/
  ```

### 2. 版本兼容性
- 确保使用的依赖版本兼容
- 对于Android构建，使用Java 17或更高版本：
  ```yaml
  - name: Setup Java
    uses: actions/setup-java@v4
    with:
      distribution: 'temurin'
      java-version: '17'
  ```

### 3. 重复操作处理
- 检查资源是否已存在，避免重复操作导致错误
- 例如，在添加Android平台前检查目录是否存在：
  ```yaml
  - name: Add Android platform
    run: |
      if [ ! -d "android" ]; then
        npx cap add android
      else
        echo "Android platform already exists, skipping add"
      fi
  ```

### 4. 废弃功能注意
- 及时关注框架更新，避免使用已被废弃的功能
- 例如，Next.js 14中当配置了`output: 'export'`时，不需要再运行`next export`命令

### 5. 构建产物处理
- 不要假设构建产物在固定路径，使用灵活的方式查找文件
- 使用find命令搜索特定类型的文件：
  ```yaml
  - name: Find output files
    run: |
      find android/app/build/outputs -name "*.aab" -type f || echo "No .aab files found"
      find android/app/build/outputs -name "*.apk" -type f || echo "No .apk files found"
  ```
- 在上传artifact时使用通配符路径确保捕获所有相关文件：
  ```yaml
  - name: Upload artifacts
    uses: actions/upload-artifact@v4
    with:
      name: android-builds
      path: android/app/build/outputs/**/*.apk
  ```

### 6. 密钥库和签名管理
- 使用keytool生成Android签名密钥库：
  ```bash
  keytool -genkey -v -keystore my-upload-key.keystore -alias my-key-alias -keyalg RSA -keysize 2048 -validity 10000
  ```
- 将密钥库文件转换为Base64格式用于GitHub Secrets：
  ```bash
  # Linux/macOS (ensure single line output)
  base64 -i my-upload-key.keystore | tr -d '\n\r'
  ```
- 在工作流中安全地使用密钥库信息，通过环境变量传递敏感数据
- 仅在生产构建中启用签名功能
- 使用条件逻辑，当secrets存在时启用签名，否则构建未签名版本
- 使用`base64 -di`命令确保即使Base64字符串包含格式字符也能正确解码

### 7. 条件执行和错误处理
- 实现条件执行，使工作流在不同配置下都能运行
- 提供清晰的错误日志和状态信息
- 优雅处理缺失的secrets情况
- 使用适当的错误处理和回退机制

### 5. 构建产物处理
- 不要假设构建产物在固定路径，使用灵活的方式查找文件
- 使用find命令搜索特定类型的文件：
  ```yaml
  - name: Find output files
    run: |
      find android/app/build/outputs -name "*.aab" -type f || echo "No .aab files found"
      find android/app/build/outputs -name "*.apk" -type f || echo "No .apk files found"
  ```
- 在上传artifact时使用通配符路径确保捕获所有相关文件：
  ```yaml
  - name: Upload artifacts
    uses: actions/upload-artifact@v4
    with:
      name: android-builds
      path: android/app/build/outputs/**/*.apk
  ```