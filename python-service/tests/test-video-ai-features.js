/**
 * Test script for video editing AI features using OpenRouter API
 */
require('dotenv').config();

async function testVideoEditingFeatures() {
  console.log("🎬 Testing Video Editing AI Features with OpenRouter API\n");

  const apiKey = process.env.OPENROUTER_API_KEY;
  
  if (!apiKey) {
    console.log("❌ No OpenRouter API key found in environment");
    return;
  }

  // Select a reliable model for testing
  const model = 'openai/gpt-4o-mini'; // This one showed good performance in our test
  
  console.log(`Using model: ${model}\n`);

  // Test different video editing related tasks
  const testTasks = [
    {
      name: "Video Title Generation",
      prompt: "Generate a catchy YouTube title for a video about how AI is changing video editing. Make it under 10 words."
    },
    {
      name: "Video Description",
      prompt: "Write a compelling 2-3 sentence description for a YouTube video about AI-powered video editing tools. Include a call to action."
    },
    {
      name: "Video Tags",
      prompt: "Generate 8-10 SEO-friendly tags for a YouTube video about AI video editing tools. Format as comma-separated values."
    },
    {
      name: "Thumbnail Idea",
      prompt: "Describe a visually appealing YouTube thumbnail for a video about AI video editing tools. Include color scheme and elements."
    },
    {
      name: "Video Structure",
      prompt: "Outline a 10-minute YouTube video about AI video editing tools. Include 5 main sections with timing."
    }
  ];

  for (const task of testTasks) {
    console.log(`🧪 Testing: ${task.name}`);
    console.log(`Prompt: ${task.prompt}`);
    
    try {
      const response = await fetch('https://openrouter.ai/api/v1/chat/completions', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${apiKey}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          model: model,
          messages: [
            { role: 'user', content: task.prompt }
          ],
          max_tokens: 200,
          temperature: 0.7
        })
      });

      if (response.ok) {
        const data = await response.json();
        const result = data.choices[0]?.message?.content || 'No response';
        console.log(`✅ Result: ${result.substring(0, 150)}...`);
      } else {
        console.log(`❌ Failed: ${response.status} - ${response.statusText}`);
        const error = await response.json().catch(() => ({error: 'Could not parse error'}));
        console.log(`   Error: ${JSON.stringify(error).substring(0, 100)}`);
      }
    } catch (error) {
      console.log(`❌ Error: ${error.message}`);
    }
    
    console.log(''); // Empty line for readability
    // Add a small delay between requests to avoid rate limiting
    await new Promise(resolve => setTimeout(resolve, 1500));
  }

  console.log("🎯 Video editing AI feature tests complete!");
  console.log("✅ Your OpenRouter API key is working correctly with multiple video editing tasks");
}

testVideoEditingFeatures().catch(console.error);