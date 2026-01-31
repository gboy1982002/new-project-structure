# Auto Video Editor - Architecture Overview

## Overview
This document provides a comprehensive overview of the architecture of the Auto Video Editor application, detailing the various components, their interactions, and the overall system design.

## High-Level Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│   API Layer     │    │ Business Logic   │    │ Data Management  │
│                 │    │                  │    │                  │
│  Flask Routes   │◄──►│  API Services    │◄──►│  Database        │
│  (/api/*)       │    │  Task Manager    │    │  (SQLAlchemy)    │
│                 │    │  Cache Manager   │    │                  │
└─────────────────┘    │  API Key Mgmt   │    │  Cache Layer     │
                       │                  │    │  (Redis/Memory)  │
                       └──────────────────┘    └──────────────────┘
                                ▲
                                │
                       ┌──────────────────┐
                       │  Core Modules    │
                       │                  │
                       │  Video Processor │
                       │  AI Editor       │
                       │  Editing WF      │
                       │  API Pool Mgmt   │
                       └──────────────────┘
```

## Component Details

### 1. API Layer
- **Framework**: Flask-based REST API
- **Routes**:
  - `/upload` - Upload video files
  - `/edit` - Basic video editing
  - `/edit-enhanced` - Enhanced AI-powered editing
  - `/status/<task_id>` - Get task status
  - `/download/<filename>` - Download edited video
  - `/health` - Health check endpoint
  - `/api-keys` - API key management
  - `/stats` - System statistics

### 2. Business Logic Layer
#### API Service Layer
- **Location**: `src/services/api_service.py`
- **Responsibilities**:
  - Orchestration between different services
  - High-level business logic
  - Request/response formatting
  - Caching integration

#### Task Manager
- **Location**: `src/core/task_manager.py`
- **Responsibilities**:
  - Task lifecycle management
  - Progress tracking
  - Status updates
  - Database synchronization

#### API Key Service
- **Location**: `src/services/api_key_service.py`
- **Responsibilities**:
  - API key rotation
  - Quota management
  - Key selection strategies
  - Database synchronization

### 3. Data Management Layer
#### Database Service
- **Location**: `src/services/database_service.py`
- **Technology**: SQLAlchemy ORM
- **Features**:
  - User management
  - Video metadata storage
  - Task tracking
  - API key management
  - Transaction management

#### Models
- **Location**: `src/database/models.py`
- **Tables**:
  - `users`: User accounts and settings
  - `videos`: Video file metadata
  - `tasks`: Task lifecycle tracking
  - `api_keys`: API key management
  - `system_settings`: Configuration settings

#### Cache Manager
- **Location**: `src/cache/cache_manager.py`
- **Features**:
  - Redis or in-memory caching
  - Automatic serialization/deserialization
  - TTL management
  - Performance optimization

### 4. Core Processing Modules
#### Video Processor
- **Location**: `src/core/video_processor.py`
- **Features**:
  - Video file operations
  - Format conversion
  - Scene detection
  - Quality analysis

#### AI Editor
- **Location**: `src/core/ai_editor.py`
- **Features**:
  - Multi-model AI integration
  - Content analysis
  - Highlight extraction
  - Suggestion generation

#### Editing Workflow
- **Location**: `src/core/editing_workflow.py`
- **Features**:
  - Basic editing pipeline
  - Parameter validation
  - Task orchestration

#### Enhanced Editing Workflow
- **Location**: `src/core/enhanced_editing_workflow.py`
- **Features**:
  - Advanced AI analysis
  - Multi-stage processing
  - Quality assurance

#### API Pool Manager
- **Location**: `src/core/api_pool_manager.py`
- **Features**:
  - API key rotation
  - Load balancing
  - Quota management
  - Failover handling

## Data Flow

### Task Creation Flow
1. API receives edit request
2. API Service validates parameters
3. Database Service creates task record
4. Task Manager creates in-memory task
5. Background process starts
6. Progress updates stored in both memory and DB

### API Key Selection Flow
1. Service requests key for model type
2. API Key Service checks available keys
3. Pool Manager applies selection strategy
4. Key usage is tracked in database
5. Quotas are updated across all layers

### Caching Strategy
- Short-term caching (30s) for frequently changing data (task status)
- Medium-term caching (10-60 min) for semi-static data (API keys, user videos)
- Long-term caching (1-24h) for static configuration data

## Configuration

### Environment Variables
- `DATABASE_URL`: Database connection string
- `USE_REDIS`: Enable Redis caching
- `REDIS_HOST`, `REDIS_PORT`: Redis connection settings
- `MAX_CONCURRENT_TASKS`: Maximum parallel processing
- API keys for different providers

### Configuration File
- **Location**: `config.py`
- Contains all application settings
- Environment variable fallbacks
- Type validation

## Monitoring & Health Checks

### Health Endpoints
- `/health`: Overall system health
- Individual component checks (database, cache)

### Metrics
- System statistics endpoint
- API key utilization
- Task queue status
- Performance metrics

## Error Handling

### Graceful Degradation
- Fallback to memory cache if Redis unavailable
- Continue operation if database temporarily unavailable
- API key failover mechanisms

### Logging
- Structured logging with levels
- Component-specific loggers
- Error tracking and debugging

## Deployment Considerations

### Scalability
- Database connection pooling
- Redis cluster support
- Horizontal scaling readiness
- Task queue management

### Security
- API key encryption at rest
- Input validation
- Rate limiting considerations
- Secure file handling

## Future Extensions

### Planned Features
- Message queue integration (Celery)
- Distributed processing
- Advanced analytics
- User dashboard

### Architecture Evolution
- Microservice readiness
- Event-driven architecture
- Container orchestration
- Cloud-native deployment