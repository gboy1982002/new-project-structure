/**
 * Test script to verify Ollama integration with Auto Video Editor
 * This script tests the actual Ollama API functionality
 */

const axios = require('axios');

class OllamaTester {
  constructor() {
    this.apiUrl = process.env.OLLAMA_API_URL || 'http://localhost:11434/api';
  }

  async testConnection() {
    console.log("🔍 Testing Ollama Connection...\n");
    
    try {
      // Test connection to Ollama
      const response = await axios.get(`${this.apiUrl}/tags`);
      console.log("✅ Ollama connection successful!");
      console.log("📦 Available models:", response.data.models?.length || 0);
      
      if (response.data.models && response.data.models.length > 0) {
        console.log("📋 Model list:");
        response.data.models.forEach(model => {
          console.log(`   - ${model.name} (${(model.size/1024/1024/1024).toFixed(1)} GB)`);
        });
      } else {
        console.log("⚠️  No models available. You may need to pull a model first.");
        console.log("   Run: ollama pull llama2");
      }
      console.log("");
      return true;
    } catch (error) {
      console.error("❌ Ollama connection failed:", error.message);
      return false;
    }
  }

  async testTextGeneration() {
    console.log("🤖 Testing Text Generation with Ollama...\n");
    
    // Check if we have a model available
    try {
      const modelsResponse = await axios.get(`${this.apiUrl}/tags`);
      if (!modelsResponse.data.models || modelsResponse.data.models.length === 0) {
        console.log("⚠️  No models available for testing. Please download a model first.");
        console.log("   Example: ollama pull llama2");
        return false;
      }
      
      // Use the first available model
      const modelName = modelsResponse.data.models[0].name;
      console.log(`📝 Using model: ${modelName}`);
      
      // Test text generation
      const testPrompt = "Generate a short, creative title for a video about artificial intelligence advancements in 2026. Keep it under 10 words.";
      
      console.log("💬 Input prompt:", testPrompt);
      console.log("\n⏳ Generating response...");
      
      const response = await axios.post(
        `${this.apiUrl}/generate`,
        {
          model: modelName,
          prompt: testPrompt,
          stream: false,
          options: {
            num_predict: 50,
            temperature: 0.7,
          }
        },
        {
          headers: {
            'Content-Type': 'application/json',
          },
          timeout: 60000,
        }
      );
      
      if (response.data && response.data.response) {
        console.log("✅ Text generation successful!");
        console.log("📄 Generated text:", response.data.response.trim());
        console.log("");
        return true;
      } else {
        console.log("❌ Unexpected response format");
        return false;
      }
    } catch (error) {
      console.error("❌ Text generation failed:", error.message);
      if (error.code === 'ECONNREFUSED') {
        console.log("   Make sure Ollama service is running with: ollama serve");
      } else if (error.response?.status === 404) {
        console.log("   Model might not be pulled yet. Try: ollama pull llama2");
      }
      return false;
    }
  }

  async runFullTest() {
    console.log("🚀 Testing Ollama Integration for Auto Video Editor\n");
    console.log("This will test actual functionality of the free Ollama service.\n");
    
    const connectionOk = await this.testConnection();
    
    if (connectionOk) {
      await this.testTextGeneration();
    }
    
    console.log("🎯 Test Summary:");
    console.log("- Ollama provides completely free, local AI processing");
    console.log("- No API keys required");
    console.log("- Runs locally, respecting privacy");
    console.log("- Supports multiple open-source models");
    console.log("- Can be integrated into Auto Video Editor for free AI features");
    
    console.log("\n📋 Next steps to use in Auto Video Editor:");
    console.log("1. Ensure ollama service is running: ollama serve");
    console.log("2. Pull required models: ollama pull llama2 (or other models)");
    console.log("3. The AI service will automatically detect and use Ollama when available");
    console.log("4. Ollama will be used as fallback when other services aren't configured");
  }
}

async function main() {
  const tester = new OllamaTester();
  await tester.runFullTest();
}

// Run the test
main().catch(console.error);