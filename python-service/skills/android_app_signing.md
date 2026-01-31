# Android应用签名技能

## 概述
Android应用在发布到Google Play商店之前必须进行数字签名。本技能涵盖了如何在GitHub Actions工作流中安全地实现Android应用签名。

## 核心技能

### 1. 密钥库（Keystore）创建
- 使用keytool创建密钥库
- 安全地存储密钥库文件和密码

### 2. GitHub Secrets使用
- 将敏感信息存储在GitHub仓库的Secrets中
- 在工作流中安全地引用这些值

### 3. 自动化签名过程
- 在CI/CD流程中集成签名步骤
- 确保只有发布的构建才进行签名

## 工作流程

### 1. 生成密钥库
使用keytool命令行工具生成密钥库：
```bash
keytool -genkey -v -keystore my-upload-key.keystore -alias my-key-alias -keyalg RSA -keysize 2048 -validity 10000
```

执行上述命令后，您需要提供以下信息：
- 密钥库密码
- 姓名和姓氏
- 组织单位
- 组织名称
- 城市或区域
- 省/州名称
- 国家代码
- 密钥密码

### 2. 获取密钥库的Base64编码
生成密钥库文件后，将其转换为Base64格式：
```bash
# Linux/macOS
base64 -i my-upload-key.keystore | tr -d '\n'

# Windows (PowerShell)
[Convert]::ToBase64String([IO.File]::ReadAllBytes("my-upload-key.keystore"))
```

### 3. 设置GitHub Secrets
在仓库的Settings > Secrets and variables > Actions中添加：
- `ANDROID_KEYSTORE_BASE64` - Base64编码的密钥库文件
- `ANDROID_KEYSTORE_PASSWORD` - 密钥库密码
- `ANDROID_KEY_ALIAS` - 密钥别名
- `ANDROID_KEY_PASSWORD` - 密钥密码

### 3. 更新build.gradle文件
在android/app/build.gradle中添加签名配置：
```gradle
android {
    signingConfigs {
        release {
            keyAlias System.getenv("ANDROID_KEY_ALIAS")
            keyPassword System.getenv("ANDROID_KEY_PASSWORD")
            storeFile file(System.getenv("ANDROID_KEYSTORE_PATH"))
            storePassword System.getenv("ANDROID_KEYSTORE_PASSWORD")
        }
    }
    buildTypes {
        release {
            signingConfig signingConfigs.release
        }
    }
}
```

### 4. 更新GitHub工作流
在工作流中添加解码和签名步骤：
```yaml
- name: Decode Keystore
  run: |
    echo "${{ secrets.ANDROID_KEYSTORE_BASE64 }}" | base64 -d > ${{ runner.temp }}/upload-keystore.jks

- name: Set up signing
  run: |
    echo "STORE_PATH=${{ runner.temp }}/upload-keystore.jks" >> $GITHUB_ENV
  env:
    ANDROID_KEYSTORE_BASE64: ${{ secrets.ANDROID_KEYSTORE_BASE64 }}

- name: Build signed APK
  run: |
    cd android
    ./gradlew assembleRelease --no-daemon
  env:
    ANDROID_KEYSTORE_PATH: ${{ runner.temp }}/upload-keystore.jks
    ANDROID_KEYSTORE_PASSWORD: ${{ secrets.ANDROID_KEYSTORE_PASSWORD }}
    ANDROID_KEY_ALIAS: ${{ secrets.ANDROID_KEY_ALIAS }}
    ANDROID_KEY_PASSWORD: ${{ secrets.ANDROID_KEY_PASSWORD }}
```

## 常见问题及解决方案

### 1. 密钥库安全问题
**问题**: 直接在代码库中存储密钥库文件
**解决方案**: 
- 将密钥库文件编码为Base64字符串并存储在GitHub Secrets中
- 使用临时目录存储解码后的密钥库文件
- 确保密钥库文件不在Git提交范围内（添加到.gitignore）

### 2. 环境变量传递问题
**问题**: Gradle任务无法访问环境变量
**解决方案**: 
- 确保在运行Gradle命令时通过env参数传递必要的环境变量
- 使用$GITHUB_ENV文件设置环境变量供后续步骤使用

### 3. 签名配置问题
**问题**: 构建时提示签名配置错误
**解决方案**: 
- 确认build.gradle中的签名配置语法正确
- 验证密钥库文件、密码和别名的准确性
- 确保密钥库路径在构建环境中可访问

### 4. 权限问题
**问题**: 构建过程中出现权限错误
**解决方案**: 
- 确保密钥库文件具有适当的读取权限
- 使用chmod命令设置必要权限

## 最佳实践

1. **安全第一**：绝不在代码库中存储敏感信息
2. **备份密钥库**：安全备份密钥库文件，防止丢失
3. **定期更新**：定期更换密钥库以提高安全性
4. **测试验证**：在正式发布前测试签名应用的安装和运行
5. **版本控制**：使用不同的密钥库分别用于测试和生产环境