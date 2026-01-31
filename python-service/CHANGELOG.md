# Changelog

All notable changes to the Auto Video Editor project will be documented in this file.

## [Unreleased] - 2026-01-31

### Added
- **API Pool Management System**: Complete implementation of API key pooling with round-robin scheduling, quota management, and failover capabilities
- **Multi-Model Support**: Enhanced support for OpenAI, Gemini, Qwen, MinMax, Kimi, and ElevenLabs APIs with automatic key rotation
- **Enhanced Video Processing**: Advanced video analysis, stabilization, filtering, and special effects
- **Enhanced AI Editor**: Multi-model AI analysis with deep content understanding and advanced editing suggestions
- **Enhanced Editing Workflow**: Multi-stage processing pipeline with quality assurance checks
- **New API Endpoint**: Added `/edit-enhanced` endpoint for advanced editing with multi-model AI analysis
- **Quality Assurance**: Built-in checks for audio-video sync, color consistency, and transition smoothness

### Changed
- **Model Integration**: Updated all model classes to utilize the new API pool system
- **Configuration**: Enhanced configuration system to support multiple API keys per model
- **Performance**: Optimized API key selection algorithms for faster response times
- **Architecture**: Modularized components for better maintainability and extensibility

### Fixed
- **Import Issues**: Resolved moviepy import compatibility for version 2.x
- **Syntax Errors**: Fixed f-string syntax errors in workflow modules
- **Dependency Management**: Proper handling of optional dependencies with graceful fallbacks

### Security
- **Key Rotation**: Implemented secure key rotation without service interruption
- **Access Control**: Enhanced access control through centralized API key management

## [0.2.0] - 2026-01-31

### Added
- **Multi-Model AI Analysis**: Support for multiple AI models (GPT-4 Vision, Gemini, Qwen, Kimi, MinMax)
- **API Pool Management**: Multi-key rotation, quota tracking, and failover capabilities
- **Enhanced Video Processing**: Advanced scene detection, highlight extraction, and video stabilization
- **Quality Assurance**: Automated checks for output quality
- **Extended Format Support**: Additional video formats (m4v, webm)

## [0.1.0] - 2026-01-31

### Added
- **Core Architecture**: Flask REST API with modular design
- **AI Editor**: Content analysis and editing suggestion generation
- **Video Processor**: Basic video processing capabilities
- **Task Management**: Asynchronous task handling
- **Basic Editing Workflow**: Complete video editing pipeline