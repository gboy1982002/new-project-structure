/**
 * Test script for OpenRouter API with correct model IDs
 */
require('dotenv').config();

async function testOpenRouterModels() {
  console.log("🚀 Testing OpenRouter API with valid model IDs\n");

  const apiKey = process.env.OPENROUTER_API_KEY;
  
  if (!apiKey) {
    console.log("❌ No OpenRouter API key found in environment");
    return;
  }

  // Test with a few popular models that are likely to be available
  const testPrompts = [
    {
      model: 'openchat/openchat-7b',
      name: 'OpenChat 7B'
    },
    {
      model: 'microsoft/orca-2-7b',
      name: 'Orca 2 7B'
    },
    {
      model: 'google/gemma-7b-it',
      name: 'Gemma 7B'
    },
    {
      model: 'nousresearch/nous-hermes-2-mistral-7b-dpo',
      name: 'Nous Hermes 2 Mistral 7B DPO'
    }
  ];

  for (const prompt of testPrompts) {
    console.log(`🧪 Testing ${prompt.name} (${prompt.model})...`);
    
    try {
      const response = await fetch('https://openrouter.ai/api/v1/chat/completions', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${apiKey}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          model: prompt.model,
          messages: [
            { role: 'user', content: 'Say hello and mention that you are a video editing assistant.' }
          ],
          max_tokens: 50,
          temperature: 0.7
        })
      });

      if (response.ok) {
        const data = await response.json();
        const message = data.choices[0]?.message?.content || 'No response';
        console.log(`✅ Success: ${message.substring(0, 60)}...`);
      } else {
        console.log(`❌ Failed: ${response.status} - ${response.statusText}`);
        const error = await response.text();
        console.log(`   Error: ${error.substring(0, 100)}`);
      }
    } catch (error) {
      console.log(`❌ Error: ${error.message}`);
    }
    
    // Add a small delay between requests to avoid rate limiting
    await new Promise(resolve => setTimeout(resolve, 1000));
  }

  console.log("\n🎯 Testing complete!");
}

testOpenRouterModels().catch(console.error);