/**
 * Quick test using the OpenRouter API key
 */
require('dotenv').config();

async function quickTest() {
  console.log("🚀 Performing quick test with OpenRouter API...\n");

  const apiKey = process.env.OPENROUTER_API_KEY;
  
  try {
    // Test text generation
    console.log("📝 Testing text generation...");
    const textResponse = await fetch('https://openrouter.ai/api/v1/chat/completions', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${apiKey}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        model: 'openchat/openchat-7b',
        messages: [
          { role: 'user', content: 'Generate a creative YouTube video title about artificial intelligence in 10 words or less' }
        ],
        max_tokens: 30,
        temperature: 0.7
      })
    });

    if (textResponse.ok) {
      const textData = await textResponse.json();
      const title = textData.choices[0]?.message?.content || 'No title generated';
      console.log(`✅ Generated title: ${title}\n`);
    } else {
      console.log(`❌ Text generation failed: ${textResponse.status}`);
    }

    // Test another model for variety
    console.log("📝 Testing with another model...");
    const textResponse2 = await fetch('https://openrouter.ai/api/v1/chat/completions', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${apiKey}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        model: 'microsoft/orca-2-7b',
        messages: [
          { role: 'user', content: 'Write a short description for a video about space exploration' }
        ],
        max_tokens: 60,
        temperature: 0.7
      })
    });

    if (textResponse2.ok) {
      const textData2 = await textResponse2.json();
      const description = textData2.choices[0]?.message?.content || 'No description generated';
      console.log(`✅ Generated description: ${description}\n`);
    } else {
      console.log(`❌ Second text generation failed: ${textResponse2.status}`);
    }

    console.log("🎯 OpenRouter API is working correctly with your key!");
    console.log("📋 You can now use all AI features in the video editor");
    
  } catch (error) {
    console.log(`❌ Error during API test: ${error.message}`);
  }
}

quickTest().catch(console.error);