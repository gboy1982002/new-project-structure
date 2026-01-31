/**
 * Test script for OpenRouter API with working model IDs from the API response
 */
require('dotenv').config();

async function testWorkingModels() {
  console.log("🚀 Testing OpenRouter API with confirmed working models\n");

  const apiKey = process.env.OPENROUTER_API_KEY;
  
  if (!apiKey) {
    console.log("❌ No OpenRouter API key found in environment");
    return;
  }

  // Test with models from the API response that are likely to be available
  const testPrompts = [
    {
      model: 'openai/gpt-3.5-turbo',
      name: 'OpenAI GPT-3.5 Turbo'
    },
    {
      model: 'openai/gpt-4o-mini',
      name: 'OpenAI GPT-4o Mini'
    },
    {
      model: 'anthropic/claude-3.5-sonnet',
      name: 'Anthropic Claude 3.5 Sonnet'
    },
    {
      model: 'google/gemini-pro',
      name: 'Google Gemini Pro'
    },
    {
      model: 'meta-llama/llama-3.1-8b-instruct',
      name: 'Meta Llama 3.1 8B Instruct'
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
        const error = await response.json().catch(() => ({error: 'Could not parse error'}));
        console.log(`   Error: ${JSON.stringify(error).substring(0, 100)}`);
      }
    } catch (error) {
      console.log(`❌ Error: ${error.message}`);
    }
    
    // Add a small delay between requests to avoid rate limiting
    await new Promise(resolve => setTimeout(resolve, 1000));
  }

  // Also test a few free models if available
  console.log("\n🧪 Testing free models (if available)...");
  
  const freeTestPrompts = [
    {
      model: 'google/gemma-3-4b-it:free',
      name: 'Google Gemma 3 4B (free)'
    },
    {
      model: 'meta-llama/llama-3.2-3b-instruct:free',
      name: 'Meta Llama 3.2 3B Instruct (free)'
    },
    {
      model: 'mistralai/mistral-small-3.1-24b-instruct:free',
      name: 'Mistral Small 3.1 24B (free)'
    }
  ];
  
  for (const prompt of freeTestPrompts) {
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
        const error = await response.json().catch(() => ({error: 'Could not parse error'}));
        console.log(`   Error: ${JSON.stringify(error).substring(0, 100)}`);
      }
    } catch (error) {
      console.log(`❌ Error: ${error.message}`);
    }
    
    // Add a small delay between requests to avoid rate limiting
    await new Promise(resolve => setTimeout(resolve, 1000));
  }

  console.log("\n🎯 Testing complete!");
}

testWorkingModels().catch(console.error);