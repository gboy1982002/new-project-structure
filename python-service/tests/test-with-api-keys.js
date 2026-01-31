/**
 * Simplified test script for API keys
 * This script tests whether API keys are properly configured
 */

require('dotenv').config();

async function testAPIConfigurations() {
  console.log("🔍 Testing API Key Configurations\n");
  
  const hfKey = process.env.HUGGINGFACE_API_KEY;
  const orKey = process.env.OPENROUTER_API_KEY;
  
  console.log("📋 Current Configuration:");
  console.log(`Hugging Face API: ${hfKey ? '✅ Configured' : '❌ Not configured'}`);
  console.log(`OpenRouter API: ${orKey ? '✅ Configured' : '❌ Not configured'}`);
  console.log('');
  
  // Test Hugging Face if configured
  if (hfKey) {
    console.log("🧪 Testing Hugging Face API...");
    try {
      // Test basic connectivity
      const response = await fetch('https://api-inference.huggingface.co/models', {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${hfKey}`
        }
      });
      
      if (response.ok) {
        console.log('✅ Hugging Face API connection successful');
        console.log(`📊 Status: ${response.status}`);
      } else {
        console.log(`❌ Hugging Face API connection failed: ${response.status}`);
        const errorText = await response.text();
        console.log(`📝 Error: ${errorText.substring(0, 100)}...`);
      }
    } catch (error) {
      console.log(`❌ Hugging Face API test error: ${error.message}`);
    }
  } else {
    console.log("💡 To test Hugging Face API, add your key to .env file:");
    console.log("   HUGGINGFACE_API_KEY=your_actual_key_here");
    console.log("   Get your key from: https://huggingface.co/settings/tokens\n");
  }
  
  // Test OpenRouter if configured
  if (orKey) {
    console.log("\n🧪 Testing OpenRouter API...");
    try {
      const response = await fetch('https://openrouter.ai/api/v1/models', {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${orKey}`
        }
      });
      
      if (response.ok) {
        console.log('✅ OpenRouter API connection successful');
        console.log(`📊 Status: ${response.status}`);
      } else {
        console.log(`❌ OpenRouter API connection failed: ${response.status}`);
        const errorData = await response.json().catch(() => ({}));
        console.log(`📝 Error: ${JSON.stringify(errorData, null, 2)}`);
      }
    } catch (error) {
      console.log(`❌ OpenRouter API test error: ${error.message}`);
    }
  } else {
    console.log("\n💡 To test OpenRouter API, add your key to .env file:");
    console.log("   OPENROUTER_API_KEY=your_actual_key_here");
    console.log("   Get your key from: https://openrouter.ai/keys\n");
  }
  
  console.log("\n🚀 Ready to Use:");
  if (hfKey || orKey) {
    console.log("✅ At least one API service is configured");
    console.log("📋 You can now use the AI features in the video editor");
    console.log("💡 Remember to store your .env file securely and don't commit it to Git");
  } else {
    console.log("⚠️  No API keys configured - application will run in demo mode");
    console.log("📝 Add API keys to .env file to unlock full functionality");
  }
  
  console.log("\n🔐 Security Reminder:");
  console.log("- Never share your API keys publicly");
  console.log("- Store .env file outside of version control");
  console.log("- Regularly rotate your API keys");
  console.log("- Monitor usage to avoid unexpected charges");
}

// Run the tests
testAPIConfigurations().catch(console.error);