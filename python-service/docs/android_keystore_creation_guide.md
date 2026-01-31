# Android Keystore 创建指南

## 概述
Android应用在发布到Google Play商店之前必须进行数字签名。本指南将详细介绍如何创建keystore文件。

## 方法一：使用命令行工具 (推荐)

### 1. 生成密钥库
打开终端或命令提示符，运行以下命令：

```bash
keytool -genkey -v -keystore my-upload-key.keystore -alias my-key-alias -keyalg RSA -keysize 2048 -validity 10000
```

### 2. 填写所需信息
执行命令后，系统会提示您输入以下信息：

- **Enter keystore password**: 输入密钥库密码（请记住这个密码）
- **Re-enter new password**: 再次输入密钥库密码
- **What is your first and last name?**: 输入您的姓名
- **What is the name of your organizational unit?**: 输入组织单位名称
- **What is the name of your organization?**: 输入组织名称
- **What is your city or locality?**: 输入城市名称
- **What is the name of your State or Province?**: 输入省/州名称
- **What country are you in?**: 输入国家代码（如CN表示中国）
- **Is CN=... correct?**: 确认信息无误后输入 y

### 3. 生成Base64编码
创建密钥库后，将其转换为Base64格式：

**在Linux/macOS上：**
```bash
base64 -i my-upload-key.keystore | tr -d '\n'
```

**在Windows上（PowerShell）：**
```powershell
[Convert]::ToBase64String([IO.File]::ReadAllBytes("my-upload-key.keystore"))
```

## 方法二：使用Android Studio

### 1. 打开Android Studio
启动Android Studio并打开您的Android项目。

### 2. 生成签名密钥
- 选择 "Build" → "Generate Signed Bundle / APK"
- 选择 "APK" 或 "Android App Bundle"
- 点击 "Create new..."

### 3. 创建新密钥库
- 在弹出的对话框中，点击 "Create new..."
- 选择密钥库保存位置
- 输入密钥库密码
- 输入密钥相关信息（别名、密钥密码、有效期等）
- 点击 "OK"

## 方法三：使用OpenSSL和Keytool组合

### 1. 使用脚本生成（适用于自动化）
创建一个脚本文件 `generate-keystore.sh`：

```bash
#!/bin/bash
KEYSTORE_NAME="my-upload-key.keystore"
ALIAS_NAME="my-key-alias"
VALIDITY_DAYS=10000

echo "Generating keystore: $KEYSTORE_NAME"
echo "Please enter the keystore password when prompted."

keytool -genkey -v \
  -keystore $KEYSTORE_NAME \
  -alias $ALIAS_NAME \
  -keyalg RSA \
  -keysize 2048 \
  -validity $VALIDITY_DAYS

echo "Keystore generated successfully!"
echo "Now generating Base64 representation:"
base64 -i $KEYSTORE_NAME | tr -d '\n'
```

赋予执行权限并运行：
```bash
chmod +x generate-keystore.sh
./generate-keystore.sh
```

## 密钥库参数说明

- `-keystore`: 指定密钥库文件名
- `-alias`: 指定密钥别名
- `-keyalg`: 指定密钥算法（RSA是推荐的算法）
- `-keysize`: 指定密钥大小（2048位是推荐的大小）
- `-validity`: 指定密钥有效期（天数）

## 安全注意事项

### 重要提醒
1. **备份密钥库**：将密钥库文件保存在安全的地方，一旦丢失将无法更新应用
2. **记住密码**：密钥库密码和密钥密码都需要记住
3. **不要提交到代码库**：确保密钥库文件不在版本控制系统中
4. **限制访问权限**：只向必要人员提供密钥库访问权限

### 存储建议
- 将密钥库文件保存在安全的离线存储设备上
- 使用密码管理器保存相关密码
- 为不同环境创建不同的密钥库（开发、测试、生产）

## 验证密钥库

### 检查明细
要验证密钥库是否创建成功，可以运行：

```bash
keytool -list -v -keystore my-upload-key.keystore
```

### 检查特定别名
```bash
keytool -list -v -keystore my-upload-key.keystore -alias my-key-alias
```

## 故障排除

### 常见错误
- **"keytool not found"**: 确保已安装Java并将其添加到PATH环境变量
- **权限错误**: 确保在有写入权限的目录中执行命令
- **无效字符**: 避免在密码和名称中使用特殊字符

### Java版本要求
- 确保使用Java 8或更高版本
- 某些情况下，较新版本的keytool可能需要特定的参数格式

## 自动化集成

### CI/CD准备
将生成的Base64编码字符串存储到CI/CD系统的密钥管理系统中，如GitHub Secrets、GitLab CI/CD Variables或Jenkins Credentials。

### 环境变量
在构建脚本中，使用以下环境变量引用密钥库信息：
- `ANDROID_KEYSTORE_BASE64`
- `ANDROID_KEYSTORE_PASSWORD`
- `ANDROID_KEY_ALIAS`
- `ANDROID_KEY_PASSWORD`