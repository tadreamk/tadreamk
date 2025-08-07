#!/usr/bin/env python3
"""
Single Server Setup Example for TadReamk SDK.

This example shows the simplified setup with one server IP for both
development and production environments.
"""

import os
import sys
from pathlib import Path

# Add the parent directory to the path so we can import tadreamk
sys.path.insert(0, str(Path(__file__).parent.parent))

import tadreamk  # noqa: E402  # pylint: disable=wrong-import-position


def show_current_setup():
    """Show the current simplified setup."""
    print("TadReamk SDK - Single Server Setup")
    print("=" * 45)

    print("🎯 SIMPLIFIED CONFIGURATION:")
    print("   ✅ One server for both dev and production")
    print("   ✅ No environment switching needed")
    print("   ✅ Same IP address for all developers")
    print("   ✅ Consistent behavior across environments")

    # Show current configuration
    client = tadreamk.TadReamk(api_key="demo-key-12345678901234567890")

    print("\n📋 Current Default Configuration:")
    print(f"   🌐 Server URL: {client.config.api_url}")
    print(f"   🔒 SSL Verify: {client.config.verify_ssl}")
    print(f"   ⏱️  Timeout: {client.config.timeout}s")
    print(f"   📝 Logging: {client.config.enable_logging}")

    client.close()


def show_developer_usage():
    """Show how developers will use the SDK."""
    print("\n📋 DEVELOPER USAGE:")
    print("=" * 45)

    print("""
🚀 INSTALLATION (Same for everyone):
   pip install tadreamk

   # Or install from GitHub:
   pip install git+https://github.com/user/tadreamk.git

📝 BASIC USAGE (Same for everyone):
   import tadreamk

   # Simple - uses your server automatically
   client = tadreamk.TadReamk(api_key="your-api-key")

   # Test connection
   status = client.test_connection()
   print(f"Connected to: {{status['message']}}")

🔧 ADVANCED USAGE (If someone needs different server):
   # Override server if needed (rare)
   client = tadreamk.TadReamk(
       api_key="your-api-key",
       base_url="http://different-server:8080"
   )

🌍 ENVIRONMENT VARIABLES (Optional):
   # Set API key via environment
   export TADREAMK_API_KEY="your-api-key"

   # Then use without parameters
   client = tadreamk.TadReamk()  # Auto-loads API key and uses your server
""")


def demonstrate_usage():
    """Demonstrate actual usage."""
    print("\n🧪 LIVE DEMONSTRATION:")
    print("=" * 45)

    try:
        # Method 1: Direct API key
        print("\n1️⃣  Using direct API key:")
        client1 = tadreamk.TadReamk(api_key="demo-key-12345678901234567890")
        print(f"   ✅ Connected to: {client1.config.api_url}")
        client1.close()

        # Method 2: Environment variable
        print("\n2️⃣  Using environment variable:")
        os.environ['TADREAMK_API_KEY'] = 'demo-key-12345678901234567890'
        client2 = tadreamk.TadReamk()
        print(f"   ✅ Connected to: {client2.config.api_url}")
        client2.close()

        # Method 3: Override if needed
        print("\n3️⃣  Override server if needed:")
        client3 = tadreamk.TadReamk(
            api_key="demo-key-12345678901234567890",
            base_url="https://api.example.com"
        )
        print(f"   ✅ Connected to: {client3.config.api_url}")
        client3.close()

        # Clean up environment
        if 'TADREAMK_API_KEY' in os.environ:
            del os.environ['TADREAMK_API_KEY']

    except Exception as e:
        print(f"   ❌ Error: {e}")


def show_publishing_setup():
    """Show simplified publishing setup."""
    print("\n📦 PUBLISHING SETUP:")
    print("=" * 45)

    print("""
🎯 SIMPLIFIED WORKFLOW:

   1. Single package: "tadreamk"
   2. Single server configuration
   3. Single installation command
   4. No branch switching needed

📋 PYPI PUBLISHING:

   # Build package
   python -m build

   # Publish to PyPI
   twine upload dist/*

   # Developers install with:
   pip install tadreamk

🔧 GITHUB ACTIONS (Simple):

   on:
     push:
       tags: ['v*']

   jobs:
     publish:
       steps:
         - name: Build and publish
           run: |
             python -m build
             twine upload dist/*

✅ BENEFITS:
   - No complex CI/CD workflows
   - No branch-specific configurations
   - No environment detection needed
   - Consistent behavior for all users
   - Simple maintenance
""")


def show_configuration_file():
    """Show what's configured in the config file."""
    print("\n⚙️  CONFIGURATION FILE:")
    print("=" * 45)

    print("""
📂 File: tadreamk/config.py (Line ~30)

   Current setting:
   ────────────────────────────────────────
   base_url: str = "http://192.168.1.100:8080"
   api_version: str = "v1"

   Result:
   ────────────────────────────────────────
   All developers automatically connect to:
   http://192.168.1.100:8080/v1

🔧 TO CHANGE SERVER IP:
   1. Edit tadreamk/config.py line 30
   2. Change the base_url value
   3. Rebuild and republish package

   Example:
   base_url: str = "http://YOUR-NEW-IP:PORT"
""")


def main():
    """Run the single server setup demonstration."""
    try:
        show_current_setup()
        show_developer_usage()
        demonstrate_usage()
        show_publishing_setup()
        show_configuration_file()

        print("\n" + "=" * 45)
        print("✅ Single server setup is ready!")
        print("🎯 All developers will connect to your server automatically")

    except Exception as e:
        print(f"❌ Error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
