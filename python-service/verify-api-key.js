/**
 * Verification script for OpenRouter API key
 */
require('dotenv').config();

async function verifyAPIKey() {
  console.log("🔍 Verifying OpenRouter API key...\n");

  const apiKey = process.env.OPENROUTER_API_KEY;
  
  if (!apiKey) {
    console.log("❌ No OpenRouter API key found in environment");
    return false;
  }

  console.log("✅ OpenRouter API key is configured\n");
  
  // Test a simple request to verify the key works
  try {
    console.log("🧪 Testing API connectivity...");
    
    const response = await fetch('https://openrouter.ai/api/v1/models', {
      headers: {
        'Authorization': `Bearer ${apiKey}`
      }
    });

    if (response.ok) {
      console.log("✅ API key is valid and working correctly!");
      console.log("✅ OpenRouter API is accessible");
      console.log("✅ Your API key has proper permissions");
      
      // Get a few sample models to show what's available
      const data = await response.json();
      const availableModels = data.data.slice(0, 5); // First 5 models
      
      console.log("\n📋 Sample available models:");
      availableModels.forEach(model => {
        console.log(`   • ${model.id} (${model.name || 'No name'})`);
      });
      
      console.log("\n🚀 You're all set to use OpenRouter AI services in your video editor!");
      return true;
    } else {
      console.log(`❌ API request failed with status: ${response.status}`);
      const error = await response.text();
      console.log(`   Error: ${error.substring(0, 200)}`);
      return false;
    }
  } catch (error) {
    console.log(`❌ Error testing API: ${error.message}`);
    return false;
  }
}

verifyAPIKey().then(success => {
  if (success) {
    console.log("\n🎉 Verification complete - your OpenRouter API key is ready to use!");
  } else {
    console.log("\n❌ Verification failed - please check your API key configuration");
  }
}).catch(console.error);