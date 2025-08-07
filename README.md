# TadReamk Python SDK

[![Python versions](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

Python SDK for TadReamk API services. This package provides a simple and intuitive interface for integrating TadReamk's web services into your Python applications.

## 🚀 Features

- **Simple Authentication**: Easy API key management with environment variable support
- **Type Safety**: Full type hints and Pydantic models for robust development
- **Error Handling**: Comprehensive exception hierarchy for graceful error management
- **Retry Logic**: Built-in retry mechanisms with exponential backoff
- **Rate Limiting**: Automatic rate limit handling and request throttling
- **Logging**: Detailed logging for debugging and monitoring
- **Configuration**: Flexible configuration management

## 📦 Installation

Install directly from GitHub:

```bash
# Install latest version
pip install git+https://github.com/tadreamk/tadreamk-python.git

# Install specific version/tag
pip install git+https://github.com/tadreamk/tadreamk-python.git@v1.0.0

# For development (editable install)
git clone https://github.com/tadreamk/tadreamk-python.git
cd tadreamk-python
pip install -e .
```

## 🔧 Quick Start

### Basic Usage

```python
import tadreamk

# Initialize client with API key
client = tadreamk.TadReamk(api_key="your-api-key")

# Test connection
status = client.test_connection()
print(f"Connection status: {status['status']}")

# Get API information
info = client.get_api_info()
print(f"API version: {info['version']}")
```

### Environment Variables

```python
import os
import tadreamk

# Set environment variable
os.environ['TADREAMK_API_KEY'] = 'your-api-key'

# Client automatically loads from environment
client = tadreamk.TadReamk()
```

### Context Manager

```python
import tadreamk

with tadreamk.TadReamk(api_key="your-api-key") as client:
    result = client.test_connection()
    # Client is automatically closed when exiting context
```

## ⚙️ Configuration

The SDK automatically connects to your TadReamk server. If you need to customize the server endpoint:

```python
import tadreamk

# Custom server endpoint
client = tadreamk.TadReamk(
    api_key="your-api-key",
    base_url="http://your-custom-server:8080",
    verify_ssl=False  # For HTTP servers
)
```

### Environment Configuration

Create a `.env` file:

```env
TADREAMK_API_KEY=your-api-key
TADREAMK_BASE_URL=http://your-server:8080
TADREAMK_VERIFY_SSL=false
```

```python
import tadreamk

# Load configuration from .env file
config = tadreamk.load_config_from_env()
client = tadreamk.TadReamk(config=config)
```

## 🚨 Error Handling

The SDK provides comprehensive error handling:

```python
import tadreamk

try:
    client = tadreamk.TadReamk(api_key="your-api-key")
    result = client.get_api_info()
    
except tadreamk.TadReamkAuthenticationError as e:
    print(f"Authentication failed: {e}")
    
except tadreamk.TadReamkConnectionError as e:
    print(f"Connection error: {e}")
    
except tadreamk.TadReamkAPIError as e:
    print(f"API error: {e}")
    print(f"Status code: {e.status_code}")
    
except tadreamk.TadReamkError as e:
    print(f"General TadReamk error: {e}")
```

## 📊 Logging

Enable logging for debugging:

```python
import logging
import tadreamk

# Enable logging
logging.basicConfig(level=logging.DEBUG)

# Configure client with logging
client = tadreamk.TadReamk(
    api_key="your-api-key",
    enable_logging=True,
    log_level="DEBUG",
    log_requests=True,
    log_responses=True
)
```

## 🧪 Testing

Run the test suite:

```bash
# Install development dependencies
pip install -e .[dev]

# Run tests
pytest

# Run with coverage
pytest --cov=tadreamk

# Run specific test categories
pytest -m unit          # Unit tests only
pytest -m integration   # Integration tests only
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-feature`
3. Make your changes
4. Run tests: `pytest`
5. Run linting: `pre-commit run --all-files`
6. Commit your changes: `git commit -am 'Add new feature'`
7. Push to the branch: `git push origin feature/new-feature`
8. Submit a pull request

### Development Setup

```bash
# Clone the repository
git clone https://github.com/tadreamk/tadreamk-python.git
cd tadreamk-python

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e .[dev]

# Install pre-commit hooks
pre-commit install

# Run tests
pytest
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔗 Links

- [GitHub Repository](https://github.com/tadreamk/tadreamk-python)
- [Issue Tracker](https://github.com/tadreamk/tadreamk-python/issues)

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/tadreamk/tadreamk-python/issues)
- **Email**: support@tadreamk.com

## 📈 Changelog

See [CHANGELOG.md](CHANGELOG.md) for a detailed history of changes.

## 🔖 Version Information

- **Current Version**: 0.1.0
- **Python Support**: 3.8+
- **Server**: Configured for your TadReamk instance

---

Made with ❤️ for TadReamk developers