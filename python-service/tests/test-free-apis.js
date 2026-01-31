/**
 * Test script for free AI APIs
 * This script tests various free AI services that can be used in the video editor
 */

require('dotenv').config();
const fs = require('fs').promises;

class FreeAPITester {
  constructor() {
    this.results = {};
  }

  async testHuggingFaceAPI() {
    console.log('🔍 Testing Hugging Face API...');
    
    const apiKey = process.env.HUGGINGFACE_API_KEY;
    if (!apiKey) {
      console.log('⚠️  HUGGINGFACE_API_KEY not found in environment variables');
      console.log('📝 Get one at: https://huggingface.co/settings/tokens');
      this.results.huggingFace = { status: 'skipped', reason: 'No API key' };
      return;
    }

    try {
      const response = await fetch('https://api-inference.huggingface.co/models/gpt2', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${apiKey}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          inputs: 'Generate a creative video title about artificial intelligence:',
          parameters: {
            max_new_tokens: 20,
            temperature: 0.7
          }
        })
      });

      if (response.ok) {
        const data = await response.json();
        console.log('✅ Hugging Face API test successful!');
        console.log('📝 Response:', data[0]?.generated_text || data?.generated_text || 'No text returned');
        this.results.huggingFace = { status: 'success', response: data };
      } else {
        const errorData = await response.text();
        console.log('❌ Hugging Face API test failed:', response.status, errorData);
        this.results.huggingFace = { status: 'error', statusCode: response.status, error: errorData };
      }
    } catch (error) {
      console.log('❌ Hugging Face API test error:', error.message);
      this.results.huggingFace = { status: 'error', error: error.message };
    }
  }

  async testOpenRouterAPI() {
    console.log('\n🌐 Testing OpenRouter API...');
    
    const apiKey = process.env.OPENROUTER_API_KEY;
    if (!apiKey) {
      console.log('⚠️  OPENROUTER_API_KEY not found in environment variables');
      console.log('📝 Get one at: https://openrouter.ai/keys');
      this.results.openRouter = { status: 'skipped', reason: 'No API key' };
      return;
    }

    try {
      const response = await fetch('https://openrouter.ai/api/v1/chat/completions', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${apiKey}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          model: 'openchat/openchat-7b',
          messages: [
            { role: 'user', content: 'Generate a catchy YouTube title about futuristic technology in 10 words or less' }
          ]
        })
      });

      if (response.ok) {
        const data = await response.json();
        console.log('✅ OpenRouter API test successful!');
        console.log('📝 Response:', data.choices[0]?.message?.content || 'No content returned');
        this.results.openRouter = { status: 'success', response: data };
      } else {
        const errorData = await response.json();
        console.log('❌ OpenRouter API test failed:', response.status, errorData);
        this.results.openRouter = { status: 'error', statusCode: response.status, error: errorData };
      }
    } catch (error) {
      console.log('❌ OpenRouter API test error:', error.message);
      this.results.openRouter = { status: 'error', error: error.message };
    }
  }

  async testBrowserBasedAPI() {
    console.log('\n💻 Testing Browser-Based AI Concept...');
    
    console.log('ℹ️  Browser-based AI (using Transformers.js) does not require API keys');
    console.log('📝 It runs directly in the user\'s browser using models like DistilGPT-2');
    console.log('✅ This option is completely free and privacy-friendly');
    
    this.results.browserBased = { 
      status: 'concept', 
      note: 'Implementation would use @xenova/transformers in frontend' 
    };
  }

  async testLocalOllama() {
    console.log('\n🏠 Testing Local Ollama (if available)...');
    
    try {
      const response = await fetch('http://localhost:11434/api/tags');
      
      if (response.ok) {
        const data = await response.json();
        console.log('✅ Ollama is running!');
        console.log('📦 Available models:', data.models.map(m => m.name).join(', ') || 'None');
        
        // Test with a simple model if available
        if (data.models.length > 0) {
          const modelName = data.models[0].name;
          console.log(`🧪 Testing with model: ${modelName}`);
          
          const testResponse = await fetch('http://localhost:11434/api/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              model: modelName,
              prompt: 'Generate a short video title about space exploration',
              stream: false
            })
          });
          
          if (testResponse.ok) {
            const testData = await testResponse.json();
            console.log('✅ Ollama test successful!');
            console.log('📝 Response:', testData.response);
            this.results.ollama = { status: 'success', response: testData, models: data.models.length };
          } else {
            console.log('❌ Ollama test failed:', testResponse.status);
            this.results.ollama = { status: 'error', statusCode: testResponse.status };
          }
        } else {
          console.log('⚠️  No models available in Ollama, need to pull a model first');
          this.results.ollama = { status: 'warning', message: 'No models available' };
        }
      } else {
        console.log('⚠️  Ollama is not running or not accessible at localhost:11434');
        this.results.ollama = { status: 'unavailable', message: 'Service not accessible' };
      }
    } catch (error) {
      console.log('❌ Ollama test error (likely not running):', error.message);
      this.results.ollama = { status: 'error', error: error.message };
    }
  }

  async runAllTests() {
    console.log("🚀 Starting Free AI API Tests\n");
    console.log("This will test various free AI services that can be used in the video editor.\n");
    
    await this.testHuggingFaceAPI();
    await this.testOpenRouterAPI();
    await this.testBrowserBasedAPI();
    await this.testLocalOllama();
    
    console.log('\n📋 Test Results Summary:');
    console.log(JSON.stringify(this.results, null, 2));
    
    // Save results to file
    await fs.writeFile('api-test-results.json', JSON.stringify(this.results, null, 2));
    console.log('\n💾 Results saved to api-test-results.json');
    
    console.log('\n🎯 Recommendations Based on Test Results:');
    
    // Determine the best available option
    if (this.results.huggingFace?.status === 'success') {
      console.log('✅ Hugging Face API is ready to use - excellent for cloud-based processing');
    } else if (this.results.openRouter?.status === 'success') {
      console.log('✅ OpenRouter API is ready to use - good alternative with multiple free models');
    } else if (this.results.ollama?.status === 'success') {
      console.log('✅ Local Ollama is available - good for privacy-sensitive applications');
    } else {
      console.log('💡 For immediate testing without API keys, implement browser-based AI using Transformers.js');
      console.log('📝 This runs entirely in the user\'s browser and requires no server resources');
    }
    
    console.log('\n🔗 Next Steps:');
    console.log('1. Implement browser-based AI as the default option (no API keys required)');
    console.log('2. Add Hugging Face API integration if API key is provided');
    console.log('3. Add OpenRouter as additional fallback option');
    console.log('4. Keep Ollama as option for users with sufficient storage');
  }
}

// Run the tests
async function main() {
  const tester = new FreeAPITester();
  await tester.runAllTests();
}

main().catch(console.error);