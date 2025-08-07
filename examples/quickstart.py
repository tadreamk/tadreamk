#!/usr/bin/env python3
"""
TadReamk SDK Quick Start Example.

This example demonstrates how to get started with the TadReamk Python SDK
quickly and easily. Run this script to see the SDK in action.

Usage:
    python examples/quickstart.py
"""

import sys
from pathlib import Path

# Add the parent directory to the path so we can import tadreamk
sys.path.insert(0, str(Path(__file__).parent.parent))

import tadreamk  # noqa: E402  # pylint: disable=wrong-import-position
# pylint: disable=wrong-import-position
from tadreamk.exceptions import TadReamkError  # noqa: E402


def demonstrate_client_basics(client):
    """Demonstrate basic client functionality."""
    # 2. Show configuration
    print("2️⃣  Configuration:")
    config_dict = client.config.to_dict()
    for key, value in config_dict.items():
        if key not in ['api_key']:  # Don't show sensitive data
            print(f"   📋 {key}: {value}")
    print()

    # 3. Test authentication
    print("3️⃣  Testing authentication...")
    auth_headers = client.auth_handler.get_auth_headers()
    print(f"   🔐 Auth method: {type(client.auth_handler).__name__}")
    print(f"   🔑 API key (masked): {client.auth_handler.get_masked_key()}")
    print(f"   📤 Auth headers: {list(auth_headers.keys())}")
    print()

    # 4. List available services
    print("4️⃣  Available services:")
    services = client.list_services()
    if services:
        for service in services:
            print(f"   🔧 {service}")
    else:
        print("   ℹ️  No services registered (this is expected in the base SDK)")
    print()


def demonstrate_advanced_features(demo_api_key):
    """Demonstrate advanced SDK features."""
    # 6. Demonstrate error handling
    print("6️⃣  Error handling demonstration:")
    with tadreamk.TadReamk(api_key=demo_api_key) as test_client:
        try:
            # This will fail because we're using a demo API key
            result = test_client.test_connection()
            print(f"   ✅ Connection test: {result['status']}")
        except tadreamk.TadReamkConnectionError as e:
            print(f"   ⚠️  Connection error (expected): {e}")
        except tadreamk.TadReamkAuthenticationError as e:
            print(f"   🔒 Authentication error (expected): {e}")
        except TadReamkError as e:
            print(f"   ❌ TadReamk error (expected): {e}")
    print()

    # 7. Show how to use context manager
    print("7️⃣  Context manager usage:")
    with tadreamk.TadReamk(api_key=demo_api_key) as context_client:
        print(f"   🔄 Client in context: {type(context_client).__name__}")
        print("   ♻️  Client will be automatically closed")
    print()

    # 8. Demonstrate different auth methods
    print("8️⃣  Authentication methods:")
    api_auth = tadreamk.APIKeyAuth(demo_api_key)
    print(f"   🔑 API Key Auth: {api_auth.get_masked_key()}")

    bearer_auth = tadreamk.BearerTokenAuth("demo-bearer-token-12345")
    print(f"   🎫 Bearer Token Auth: valid={bearer_auth.is_valid()}")
    print()

    # 9. Show model usage
    print("9️⃣  Data models demonstration:")
    response_data = {
        "success": True,
        "message": "Demo response",
        "timestamp": "2024-01-15T10:30:00Z",
        "data": {"key": "value"}
    }

    api_response = tadreamk.APIResponse.from_dict(response_data)
    print(f"   📊 Response model: success={api_response.success}")
    print(f"   💬 Message: {api_response.message}")
    print(f"   📅 Timestamp: {api_response.timestamp}")
    print()


def main():
    """Quick start demonstration of TadReamk SDK."""
    print("🚀 TadReamk Python SDK - Quick Start")
    print("=" * 50)

    # For demonstration purposes, we'll use a mock API key
    demo_api_key = "demo-api-key-12345678901234567890"

    print(f"📦 SDK Version: {tadreamk.__version__}")
    print(f"🔑 Using demo API key: {demo_api_key[:8]}...")
    print()

    try:
        # 1. Initialize the client
        print("1️⃣  Initializing TadReamk client...")
        client = tadreamk.TadReamk(api_key=demo_api_key)
        print(f"   ✅ Client initialized: {client}")
        print()

        # Basic demonstrations
        demonstrate_client_basics(client)

        # 5. Demonstrate configuration management
        print("5️⃣  Configuration management:")
        print(f"   ⏱️  Default timeout: {client.config.timeout} seconds")

        with client.configure(timeout=120):
            print(f"   ⏱️  Temporary timeout: {client.config.timeout} seconds")

        print(f"   ⏱️  Restored timeout: {client.config.timeout} seconds")
        print()

        # Advanced demonstrations
        demonstrate_advanced_features(demo_api_key)

        # 10. Cleanup
        print("🔟 Cleanup:")
        client.close()
        print("   ♻️  Client resources cleaned up")
        print()

        print("✨ Quick start completed successfully!")
        print("🎯 You're ready to start using TadReamk SDK!")

    except Exception as e:
        print(f"❌ Error during quick start: {e}")
        print(f"🔍 Error type: {type(e).__name__}")
        return 1

    return 0


def show_real_usage_example():
    """Show example of real usage with environment variables."""
    print("\n" + "=" * 50)
    print("🔧 Real Usage Example")
    print("=" * 50)

    print("""
To use TadReamk SDK in your real application:

1️⃣  Install the package:
   pip install tadreamk

2️⃣  Set your API key as an environment variable:
   export TADREAMK_API_KEY="your-real-api-key"

3️⃣  Use in your Python code:
   import tadreamk

   # Client will automatically load API key from environment
   client = tadreamk.TadReamk()

   # Test connection
   status = client.test_connection()
   print(f"Status: {status['status']}")

   # Use the client for your specific needs
   # (Add your service-specific code here)

4️⃣  For production applications, consider:
   - Using proper error handling
   - Setting appropriate timeouts
   - Enabling logging for debugging
   - Using context managers for resource cleanup
""")


if __name__ == "__main__":
    EXIT_CODE = main()

    if EXIT_CODE == 0:
        show_real_usage_example()

    sys.exit(EXIT_CODE)
