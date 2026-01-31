# API Key Setup Guide

## Overview
This guide explains how to securely set up API keys for the Auto Video Editor to access cloud AI services.

## Available API Services

### 1. Hugging Face API
- **Free Tier**: ~10,000 requests/month
- **Access**: Requires API token
- **Usage**: Text and image generation

#### Getting Started:
1. Go to [Hugging Face Settings](https://huggingface.co/settings/tokens)
2. Click "New Token"
3. Give it a name (e.g., "video-editor") and select "Read" permissions
4. Copy the generated token

#### Environment Variable:
```bash
HUGGINGFACE_API_KEY=your_token_here
```

### 2. OpenRouter API
- **Free Tier**: Varies by model (some offer free usage)
- **Access**: Requires API key
- **Usage**: Text and image generation

#### Getting Started:
1. Go to [OpenRouter Dashboard](https://openrouter.ai/keys)
2. Click "Create Key"
3. Copy your new API key

#### Environment Variable:
```bash
OPENROUTER_API_KEY=your_openrouter_key_here
```

## Secure Configuration Methods

### Method 1: Environment Variables (Recommended)
Create a `.env` file in your project root:

```bash
# .env file
HUGGINGFACE_API_KEY=your_hf_token_here
OPENROUTER_API_KEY=your_openrouter_key_here
```

Then load it in your application:
```javascript
require('dotenv').config();
```

### Method 2: Command Line
```bash
# Linux/Mac
export HUGGINGFACE_API_KEY=your_token_here
export OPENROUTER_API_KEY=your_openrouter_key_here

# Windows
set HUGGINGFACE_API_KEY=your_token_here
set OPENROUTER_API_KEY=your_openrouter_key_here
```

### Method 3: Docker Environment
```yaml
# docker-compose.yml
services:
  app:
    environment:
      - HUGGINGFACE_API_KEY=${HUGGINGFACE_API_KEY}
      - OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
```

## Testing Your API Keys

### Backend Testing
```bash
cd ~/projects/auto-video-editor
cp .env.example .env  # Create template
# Edit .env to add your keys
nano .env
```

### Frontend Testing
The frontend stores API keys in localStorage:
1. Open the demo page
2. Enter your API keys in the configuration panel
3. Click "Save API Keys"

## Security Best Practices

### 1. Never Hardcode API Keys
❌ Don't do this:
```javascript
const apiKey = 'sk-1234567890abcdef';
```

✅ Do this instead:
```javascript
const apiKey = process.env.HUGGINGFACE_API_KEY;
```

### 2. Add .env to .gitignore
```bash
echo ".env" >> .gitignore
```

### 3. Restrict Permissions
```bash
chmod 600 .env  # Read/write for owner only
```

## Sample Test Script

```javascript
// test-api-keys.js
require('dotenv').config();

async function testAPIKeys() {
  const hfKey = process.env.HUGGINGFACE_API_KEY;
  const orKey = process.env.OPENROUTER_API_KEY;
  
  console.log('Testing API key configurations...');
  
  if (hfKey) {
    console.log('✅ Hugging Face API key configured');
    // Test the key by making a simple request
    try {
      const response = await fetch('https://api-inference.huggingface.co/models', {
        headers: { Authorization: `Bearer ${hfKey}` }
      });
      console.log(`Hugging Face API status: ${response.status}`);
    } catch (error) {
      console.log(`Hugging Face API test failed: ${error.message}`);
    }
  } else {
    console.log('⚠️ Hugging Face API key not configured');
  }
  
  if (orKey) {
    console.log('✅ OpenRouter API key configured');
  } else {
    console.log('⚠️ OpenRouter API key not configured');
  }
}

testAPIKeys().catch(console.error);
```

## Troubleshooting Common Issues

### API Key Not Working
1. Verify the key format matches the expected pattern
2. Check for extra spaces or characters
3. Ensure the API service allows requests from your IP/location
4. Verify your account has the required permissions

### Rate Limiting
- Free tiers often have rate limits
- Implement retry logic with exponential backoff
- Consider caching API responses to reduce calls

### CORS Issues (Frontend)
- Some APIs may have CORS restrictions for browser requests
- Backend proxying may be required for certain endpoints

## Free Tier Limits

| Service | Free Requests | Notes |
|---------|---------------|-------|
| Hugging Face | ~10,000/month | Depends on model usage |
| OpenRouter | Varies by model | Some models offer free tier |
| Leonardo AI | 250 images/day | Great for image generation |

## Testing Without API Keys

The application works in demo mode without API keys:
- Uses placeholder responses
- Shows how the interface works
- Allows development without cloud services

## Privacy Notice

Your API keys are stored:
- Locally in your environment variables
- In browser localStorage (frontend only)
- Never transmitted to third parties unnecessarily
- Not stored in the Git repository

This secure approach ensures your API keys remain protected while enabling the powerful AI features of the Auto Video Editor.