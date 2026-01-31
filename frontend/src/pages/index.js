import Head from 'next/head';
import axios from 'axios';

export default function Home() {
  const handleUpload = async (event) => {
    event.preventDefault();
    const formData = new FormData(event.target);
    formData.append('video', event.target.video.files[0]);

    try {
      const response = await axios.post('http://localhost:5001/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      console.log('Upload response:', response.data);
    } catch (error) {
      console.error('Upload error:', error);
    }
  };

  const handleAnalyze = async () => {
    try {
      const response = await axios.post('http://localhost:5001/analyze', {
        input_file: 'example.mp4', // This would come from the upload
        visual_models: ['gpt_vision', 'gemini']
      });
      console.log('Analysis response:', response.data);
    } catch (error) {
      console.error('Analysis error:', error);
    }
  };

  return (
    <div className="container">
      <Head>
        <title>Auto Video Editor</title>
        <meta name="description" content="AI-powered video editor" />
      </Head>

      <main>
        <h1>Auto Video Editor</h1>
        
        <form onSubmit={handleUpload}>
          <div>
            <label htmlFor="video">Upload Video:</label>
            <input type="file" id="video" name="video" accept="video/*" />
          </div>
          <button type="submit">Upload</button>
        </form>

        <div>
          <button onClick={handleAnalyze}>Analyze Video</button>
        </div>
      </main>

      <style jsx>{`
        .container {
          min-height: 100vh;
          padding: 0 0.5rem;
          display: flex;
          flex-direction: column;
          justify-content: center;
          align-items: center;
        }

        main {
          padding: 5rem 0;
          flex: 1;
          display: flex;
          flex-direction: column;
          justify-content: center;
          align-items: center;
        }

        form {
          margin-bottom: 2rem;
        }

        input[type="file"] {
          margin-right: 1rem;
        }
      `}</style>
    </div>
  );
}