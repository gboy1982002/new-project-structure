# Android应用完整构建与签名指南

## 概述
本文档记录了使用Next.js + Capacitor + GitHub Actions构建和签名Android应用的完整流程。

## 准备工作

### 1. 生成密钥库文件
```bash
keytool -genkey -v -keystore my-upload-key.keystore -alias my-key-alias -keyalg RSA -keysize 2048 -validity 10000
```

### 2. 获取Base64编码
```bash
# Linux/macOS (确保输出为单行)
base64 -i my-upload-key.keystore | tr -d '\n\r'

# Windows (PowerShell)
[Convert]::ToBase64String([IO.File]::ReadAllBytes("my-upload-key.keystore"))
```

**重要提示**: 确保复制的Base64字符串是纯文本，不包含任何shell提示符字符（如%，$等）。

## 配置GitHub Secrets

在GitHub仓库的Settings → Secrets and variables → Actions中添加：

- `ANDROID_KEYSTORE_BASE64`: Base64编码的密钥库文件
- `ANDROID_KEYSTORE_PASSWORD`: 密钥库密码
- `ANDROID_KEY_ALIAS`: 密钥别名
- `ANDROID_KEY_PASSWORD`: 密钥密码

## 构建行为

### 未配置签名secrets时
- 工作流会构建unsigned（未签名）的APK和AAB文件
- 适用于测试和开发阶段

### 配置了签名secrets时
- 工作流会使用提供的密钥库信息签署APK和AAB文件
- 生成的文件可用于在Google Play商店发布

## 工作流特点

### 条件执行
- 签名过程仅在推送至main分支时执行
- 当secrets存在时自动启用签名功能
- 当secrets不存在时构建未签名版本

### 错误处理
- 使用`base64 -di`命令确保即使Base64字符串包含格式字符也能正确解码
- 提供清晰的日志输出，便于调试

## 文件输出

构建完成后可在GitHub Actions的Artifacts中下载：
- `android-apk` - 包含APK文件
- `android-bundle` - 包含AAB文件

## 安全考虑

### 密钥库管理
- 妥善保管原始keystore文件
- 不要将keystore文件提交到代码库
- 定期备份密钥库文件

### Secrets管理
- 使用GitHub UI手动设置secrets
- 定期轮换敏感凭证
- 限制有访问权限的人员

## 故障排除

### Base64解码错误
- 检查Base64字符串是否包含多余字符
- 确保字符串是单行的，无换行符
- 使用`tr -d '\n\r'`命令清理输出

### 签名失败
- 验证密钥库密码、别名和密钥密码的准确性
- 确认secrets名称拼写正确
- 检查密钥库文件的有效性

## 最佳实践

1. **开发阶段**: 不配置签名secrets，快速迭代测试
2. **发布阶段**: 配置签名secrets，生成正式签名的应用
3. **版本控制**: 为每次发布创建版本标签
4. **文档记录**: 记录构建流程和配置步骤