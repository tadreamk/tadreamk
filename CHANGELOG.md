# Changelog

All notable changes to the TadReamk Python SDK will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Plans for async/await support
- Advanced service implementations
- Enhanced error recovery mechanisms
- Performance optimizations

## [0.1.0] - 2024-01-15

### Added
- Initial release of TadReamk Python SDK
- Core client implementation with authentication support
- API key and Bearer token authentication handlers
- Comprehensive configuration management
- HTTP client with retry logic and rate limiting
- Base service framework for extensible API interactions
- Complete exception hierarchy for error handling
- Type-safe models using Pydantic
- Environment variable support for configuration
- Context manager support for automatic resource cleanup
- Request/response logging capabilities
- SSL/TLS configuration options
- Comprehensive test suite with unit and integration tests
- Documentation and usage examples
- PyPI packaging configuration

### Core Features
- **Authentication**: API key and Bearer token support
- **Configuration**: Environment variables, .env files, and programmatic config
- **Error Handling**: Detailed exception hierarchy with proper error context
- **HTTP Client**: Robust client with retries, timeouts, and rate limiting
- **Models**: Type-safe request/response models
- **Services**: Extensible service framework for API endpoints
- **Logging**: Configurable logging for debugging and monitoring
- **Testing**: Comprehensive test coverage

### Developer Experience
- Type hints for IDE support and code completion
- Context manager support for resource management
- Flexible configuration options
- Clear error messages and debugging information
- Comprehensive documentation and examples

### Security
- Secure API key handling and storage
- SSL/TLS verification by default
- Input validation and sanitization
- No sensitive data logging

### Dependencies
- `requests>=2.28.0` - HTTP client
- `pydantic>=2.0.0` - Data validation and serialization
- `typing-extensions>=4.0.0` - Enhanced typing support
- `python-dotenv>=1.0.0` - Environment variable loading

### Supported Python Versions
- Python 3.8+
- Tested on Python 3.8, 3.9, 3.10, 3.11, 3.12

[Unreleased]: https://github.com/tadreamk/tadreamk-python/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/tadreamk/tadreamk-python/releases/tag/v0.1.0
