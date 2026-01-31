/**
 * Test script for free image generation APIs
 * This script tests various free image generation services that can be used in the video editor
 */

require('dotenv').config();

class ImageGenerationTester {
  constructor() {
    this.results = {};
  }

  async testHuggingFaceImageAPI() {
    console.log('🔍 Testing Hugging Face Image Generation API...');
    
    const apiKey = process.env.HUGGINGFACE_API_KEY;
    if (!apiKey) {
      console.log('⚠️  HUGGINGFACE_API_KEY not found in environment variables');
      console.log('📝 Get one at: https://huggingface.co/settings/tokens');
      this.results.huggingFaceImage = { status: 'skipped', reason: 'No API key' };
      return;
    }

    try {
      // Test with a text-to-image model
      const response = await fetch('https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-2-1', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${apiKey}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          inputs: 'a cinematic shot of a robot journalist in a newsroom, detailed, 8k',
        }),
        timeout: 30000 // 30 second timeout
      });

      if (response.ok) {
        const buffer = await response.arrayBuffer();
        const base64 = Buffer.from(buffer).toString('base64');
        console.log('✅ Hugging Face Image Generation test successful!');
        console.log('🖼️  Received image data (base64 length):', base64.length);
        this.results.huggingFaceImage = { status: 'success', imageLength: base64.length };
      } else {
        const errorData = await response.text();
        console.log('❌ Hugging Face Image Generation test failed:', response.status, errorData);
        this.results.huggingFaceImage = { status: 'error', statusCode: response.status, error: errorData };
      }
    } catch (error) {
      console.log('❌ Hugging Face Image Generation test error:', error.message);
      this.results.huggingFaceImage = { status: 'error', error: error.message };
    }
  }

  async testOpenRouterImageAPI() {
    console.log('\n🌐 Testing OpenRouter Image Generation API...');
    
    const apiKey = process.env.OPENROUTER_API_KEY;
    if (!apiKey) {
      console.log('⚠️  OPENROUTER_API_KEY not found in environment variables');
      console.log('📝 Get one at: https://openrouter.ai/keys');
      this.results.openRouterImage = { status: 'skipped', reason: 'No API key' };
      return;
    }

    try {
      // Test with an image generation model via OpenRouter
      const response = await fetch('https://openrouter.ai/api/v1/chat/completions', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${apiKey}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          model: 'black-forest-labs/flux-1-schnell',
          messages: [
            { role: 'user', content: 'Generate an image of a futuristic video editor interface with holographic displays' }
          ],
          stream: false
        })
      });

      if (response.ok) {
        const data = await response.json();
        console.log('✅ OpenRouter Image Generation test successful!');
        console.log('📝 Response structure:', Object.keys(data));
        this.results.openRouterImage = { status: 'success', response: data };
      } else {
        const errorData = await response.json();
        console.log('❌ OpenRouter Image Generation test failed:', response.status, errorData);
        this.results.openRouterImage = { status: 'error', statusCode: response.status, error: errorData };
      }
    } catch (error) {
      console.log('❌ OpenRouter Image Generation test error:', error.message);
      this.results.openRouterImage = { status: 'error', error: error.message };
    }
  }

  async testStabilityAIAPI() {
    console.log('\n🔷 Testing Stability AI Free Tier...');
    
    // Note: Stability AI typically requires paid usage, but mentioning for completeness
    console.log('ℹ️  Stability AI offers a free tier with limited generations');
    console.log('📝 Would require STABILITY_API_KEY from https://platform.stability.ai/account/usage');
    console.log('💰 Free tier includes 25 credits (~75 images) per month');
    
    this.results.stabilityAI = { 
      status: 'info', 
      note: 'Requires API key, has free tier with 25 monthly credits' 
    };
  }

  async testLeonardoAIAPI() {
    console.log('\n🎨 Testing Leonardo AI Free Tier...');
    
    // Note: Leonardo AI has a free tier
    console.log('ℹ️  Leonardo AI offers a free tier with 250 images/day');
    console.log('📝 Would require LEONARDO_API_KEY from https://app.leonardo.ai/api-access');
    console.log('💰 Free tier includes 250 images/day and 200 points');
    
    this.results.leonardoAI = { 
      status: 'info', 
      note: 'Has free tier with 250 images/day' 
    };
  }

  async testDalleExploration() {
    console.log('\n🖼️ Exploring DALL-E Options...');
    
    // Note: DALL-E is not free but mentioning for completeness
    console.log('ℹ️  DALL-E 3 via OpenAI costs but some resellers offer lower prices');
    console.log('📝 OpenRouter has some DALL-E compatible models');
    console.log('💰 Typically costs $0.04/image for 1024x1024');
    
    this.results.dalle = { 
      status: 'info', 
      note: 'Paid service, but OpenRouter may have more economical options' 
    };
  }

  async runAllTests() {
    console.log("🖼️ Starting Image Generation API Tests\n");
    console.log("This will test various free/paid image generation services that can be used in the video editor.\n");
    
    await this.testHuggingFaceImageAPI();
    await this.testOpenRouterImageAPI();
    await this.testStabilityAIAPI();
    await this.testLeonardoAIAPI();
    await this.testDalleExploration();
    
    console.log('\n📋 Image Generation Test Results:');
    console.log(JSON.stringify(this.results, null, 2));
    
    console.log('\n🎯 Recommended Approaches for Video Editor:');
    
    // Best free options
    if (this.results.huggingFaceImage?.status === 'success') {
      console.log('✅ Hugging Face image generation working - good for concept art');
    }
    
    if (this.results.openRouterImage?.status === 'success') {
      console.log('✅ OpenRouter image generation working - good for varied styles');
    }
    
    console.log('\n📝 Top Free/Paid Options for Video Thumbnails:');
    console.log('1. Leonardo AI - 250 free images/day');
    console.log('2. Hugging Face - Various free text-to-image models');
    console.log('3. OpenRouter - Access to multiple economical models');
    console.log('4. Stability AI - Paid but high quality, has free credits');
    
    console.log('\n💡 Implementation Strategy:');
    console.log('   • Default to free services (Leonardo AI or Hugging Face)');
    console.log('   • Allow users to add premium API keys for higher quality');
    console.log('   • Implement fallback chain if primary service fails');
    console.log('   • Cache generated images to avoid regeneration');
  }
}

// Run the tests
async function main() {
  const tester = new ImageGenerationTester();
  await tester.runAllTests();
}

main().catch(console.error);