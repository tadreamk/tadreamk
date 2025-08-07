# TadReamk SDK Installation Guide

## 📦 Installation from GitHub

Since this package is distributed via GitHub, users install it directly from the repository:

### For End Users

```bash
# Install latest version
pip install git+https://github.com/tadreamk/tadreamk-python.git

# Install specific version/tag
pip install git+https://github.com/tadreamk/tadreamk-python.git@v1.0.0
```

### For Development

```bash
# Clone and install in editable mode
git clone https://github.com/tadreamk/tadreamk-python.git
cd tadreamk-python
pip install -e .[dev]
```

## 🚀 Quick Usage

```python
import tadreamk

# Initialize client - automatically connects to your server
client = tadreamk.TadReamk(api_key="your-api-key")

# Test connection
status = client.test_connection()
print(f"Status: {status['status']}")
```

## ⚙️ Default Configuration

The SDK is pre-configured to connect to your TadReamk server:
- **Server**: `http://192.168.1.100:8080/v1`
- **SSL Verification**: Disabled (for HTTP)
- **Timeout**: 30 seconds
- **Retries**: 3 attempts

Users can override these settings if needed:

```python
client = tadreamk.TadReamk(
    api_key="your-api-key",
    base_url="http://different-server:8080"
)
```

## 📋 Requirements

- Python 3.8+
- requests>=2.28.0
- pydantic>=2.0.0
- typing-extensions>=4.0.0
- python-dotenv>=1.0.0
