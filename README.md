# Auto Video Editor - Multi-Service Architecture

This project implements a complete video editing solution with three separate services:

- **Frontend**: Next.js-based user interface
- **Backend**: NestJS API gateway
- **Python Service**: Video processing and AI analysis microservice

## Architecture Overview

```
┌─────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│   Next.js       │◄──►│   NestJS         │◄──►│ Python Flask     │
│   Frontend      │    │   API Gateway    │    │   Video Process  │
└─────────────────┘    └──────────────────┘    └──────────────────┘
                                                         │
                                            ┌─────────────▼─────────────┐
                                            │       Ollama              │
                                            │    (Local Models)         │
                                            └───────────────────────────┘
```

## Services

### Frontend (Next.js)
- User-friendly interface for video upload and editing
- Real-time status tracking
- Responsive design for various devices

### Backend (NestJS)
- API gateway handling requests from frontend
- Authentication and authorization
- Task orchestration between services
- Data validation and transformation

### Python Service
- Video processing and analysis
- AI-powered content understanding
- Advanced editing algorithms
- Integration with multiple AI models

## Getting Started

### Prerequisites
- Node.js (v18 or higher)
- Python (v3.13 or higher)
- Docker (for containerized deployment)
- API keys for AI services (OpenAI, Google Gemini, etc.)

### Development Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd auto-video-editor
```

2. **Set up Python service**
```bash
cd python-service
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
python app.py
```

3. **Set up Backend**
```bash
cd backend
npm install
npm run start:dev
```

4. **Set up Frontend**
```bash
cd frontend
npm install
npm run dev
```

## Environment Variables

Each service has its own environment configuration:

- `frontend/.env` - Frontend configuration
- `backend/.env` - Backend configuration
- `python-service/.env` - Python service configuration

## Docker Deployment

See `docker-compose.yml` for multi-container deployment configuration.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT