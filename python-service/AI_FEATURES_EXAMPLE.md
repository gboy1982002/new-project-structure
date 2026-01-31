# Auto Video Editor - AI Features Usage Examples

## Overview
The Auto Video Editor includes several AI-powered features that enhance video creation and editing capabilities. These features leverage OpenAI's powerful models to generate high-quality text and images.

## Configuration

### API Key Setup
First, configure your OpenAI API key in the `.env` file:

```
OPENAI_API_KEY=your-openai-api-key-here
```

## Available AI Services

### 1. Text Generation
Generate custom text content based on your prompts.

**Endpoint:** `POST /ai/generate-text`

**Request Body:**
```json
{
  "prompt": "Write an engaging introduction for a video about healthy cooking",
  "model": "gpt-3.5-turbo",
  "maxTokens": 200,
  "temperature": 0.7
}
```

### 2. Video Description Generation
Generate SEO-friendly video descriptions automatically.

**Endpoint:** `POST /ai/generate-description`

**Request Body:**
```json
{
  "title": "How to Make Healthy Smoothies",
  "topic": "Healthy eating and nutrition",
  "targetAudience": "Health-conscious individuals",
  "keywords": ["smoothie recipes", "healthy breakfast", "nutrition"],
  "videoDuration": 300
}
```

### 3. Platform-Optimized Title Generation
Generate titles optimized for specific platforms.

**Endpoint:** `POST /ai/generate-title`

**Request Body:**
```json
{
  "topic": "DIY Home Garden Tips",
  "platform": "tiktok",
  "style": "clickbait",
  "keywords": ["gardening", "DIY", "home improvement"]
}
```

### 4. Image Generation
Generate custom images for your videos.

**Endpoint:** `POST /ai/generate-image`

**Request Body:**
```json
{
  "prompt": "A vibrant garden with colorful flowers and vegetables, digital art style",
  "width": 1024,
  "height": 1024,
  "quality": "standard",
  "style": "vivid"
}
```

### 5. Subtitle Generation
Generate accurate subtitles for your videos.

**Endpoint:** `POST /ai/generate-subtitles?language=English`

**Request Body:**
```json
{
  "videoContent": "This video will show you how to create beautiful flower arrangements using seasonal blooms."
}
```

### 6. Hashtag Generation
Generate relevant hashtags for your content.

**Endpoint:** `POST /ai/generate-hashtags?platform=instagram&count=10`

**Request Body:**
```json
{
  "topic": "Healthy Cooking",
  "keywords": ["vegan", "organic", "nutrition"]
}
```

## Practical Examples

### Example 1: Complete Video Promotion Package
Generate all promotional materials for a video:

1. **Generate a title:**
```json
{
  "topic": "Quick Morning Yoga Routine",
  "platform": "youtube",
  "style": "informative"
}
```

2. **Generate a description:**
```json
{
  "title": "5-Min Morning Yoga Flow for Energy",
  "topic": "Morning yoga routines",
  "targetAudience": "Beginners interested in morning wellness",
  "keywords": ["morning yoga", "beginner yoga", "energy boost"],
  "videoDuration": 300
}
```

3. **Generate hashtags:**
```json
{
  "topic": "Morning Yoga",
  "keywords": ["yoga", "morning routine", "wellness"]
}
```

### Example 2: Custom Background Creation
Generate a custom background for your video:

```json
{
  "prompt": "Minimalist home office background with plants, soft lighting, modern design",
  "width": 1920,
  "height": 1080,
  "quality": "hd",
  "style": "natural"
}
```

## Best Practices

### For Text Generation
- Be specific with your prompts
- Include context about your target audience
- Specify the desired length when possible
- Mention the intended platform when relevant

### For Image Generation
- Describe the scene in detail
- Specify the desired style (photorealistic, digital art, etc.)
- Mention colors and lighting preferences
- Specify the required dimensions based on your video resolution

### For Video Descriptions
- Include target keywords naturally
- Keep the tone consistent with your brand
- Mention video duration to set expectations
- Include a call-to-action

## Integration with Video Processing

AI-generated content can be integrated with video processing:

1. Generate custom text overlays for your video
2. Create custom background images
3. Generate titles and descriptions for your video
4. Create promotional materials for social media

The AI services work seamlessly with the existing video processing pipeline, allowing you to create more engaging and professional-looking videos.