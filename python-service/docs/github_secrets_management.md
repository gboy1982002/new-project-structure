# GitHub Secrets Management

## Overview
GitHub Secrets provide a secure way to store sensitive information like API keys, passwords, and certificates for use in GitHub Actions workflows.

## Creating Secrets via GitHub UI (Recommended)

### Steps:
1. Navigate to your repository on GitHub
2. Go to Settings tab
3. Click on "Secrets and variables" in the left sidebar
4. Select "Actions" 
5. Click "New repository secret"
6. Enter the secret name and value
7. Click "Add secret"

## Creating Secrets via GitHub API (Advanced)

### Prerequisites:
- GitHub Personal Access Token with `repo` scope
- Repository owner or admin permissions

### Process:
1. **Get Public Key**:
   ```bash
   curl -X GET \
     -H "Authorization: Bearer $GITHUB_TOKEN" \
     -H "Accept: application/vnd.github.v3+json" \
     https://api.github.com/repos/:owner/:repo/actions/secrets/public-key
   ```

2. **Encrypt Secret Value**:
   - The secret value must be encrypted using the retrieved public key
   - Requires libsodium or similar encryption library
   - Example using Python with pynacl:
     ```python
     import nacl.encoding
     import nacl.public
     import base64

     def encrypt_secret(public_key_base64, secret_value):
         public_key = nacl.public.PublicKey(public_key_base64.encode("utf-8"), encoder=nacl.encoding.Base64Encoder)
         sealed_box = nacl.public.SealedBox(public_key)
         encrypted = sealed_box.encrypt(secret_value.encode("utf-8"))
         return base64.b64encode(encrypted).decode("utf-8")
     ```

3. **Create Secret**:
   ```bash
   curl -X PUT \
     -H "Authorization: Bearer $GITHUB_TOKEN" \
     -H "Accept: application/vnd.github.v3+json" \
     https://api.github.com/repos/:owner/:repo/actions/secrets/:secret_name \
     -d '{"key_id":"KEY_ID","encrypted_value":"ENCRYPTED_VALUE"}'
   ```

## Security Considerations

### Why Manual Creation is Recommended:
1. **Principle of Least Privilege**: Secrets should be handled by authorized personnel only
2. **Audit Trail**: Manual creation provides clearer audit logs
3. **Verification**: Manual process allows for verification of values before storage
4. **Access Control**: Reduces risk of accidental exposure through automation

### Best Practices:
1. **Naming Convention**: Use descriptive names (e.g., `PRODUCTION_DATABASE_URL`)
2. **Scope**: Limit secrets to necessary workflows only
3. **Rotation**: Regularly rotate sensitive credentials
4. **Documentation**: Document what each secret is used for
5. **Validation**: Test secrets after creation to ensure they work correctly

## Common Secret Types for Android Projects

### Signing Secrets:
- `ANDROID_KEYSTORE_BASE64`: Base64-encoded keystore file
- `ANDROID_KEYSTORE_PASSWORD`: Keystore password
- `ANDROID_KEY_ALIAS`: Key alias
- `ANDROID_KEY_PASSWORD`: Key password

### API Keys:
- `GOOGLE_SERVICES_JSON_BASE64`: Base64-encoded google-services.json
- `PLAY_CONSOLE_API_KEY`: Google Play Console API key

## Environment Variables vs Secrets

### Environment Variables:
- Plain text values in workflow files
- Visible in logs and code
- Should NOT contain sensitive data

### Secrets:
- Encrypted at rest
- Only decrypted during workflow execution
- Cannot be viewed after creation
- Appropriate for sensitive data