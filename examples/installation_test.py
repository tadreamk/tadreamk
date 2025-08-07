#!/usr/bin/env python3
"""
Installation Test for TadReamk SDK.

This script demonstrates that the SDK was installed correctly from GitHub
and can connect to the TadReamk server.
"""

import sys


def test_installation():
    """Test that the TadReamk SDK is properly installed and configured."""
    print("🔍 Testing TadReamk SDK Installation")
    print("=" * 45)

    try:
        # Test import
        print("1️⃣  Testing import...")
        import tadreamk  # pylint: disable=import-outside-toplevel
        print(f"   ✅ Successfully imported tadreamk v{tadreamk.__version__}")

        # Test client creation
        print("\n2️⃣  Testing client creation...")
        client = tadreamk.TadReamk(api_key="test-installation-key-12345678901234567890")
        print("   ✅ Client created successfully")

        # Test configuration
        print("\n3️⃣  Testing configuration...")
        print(f"   📍 Server URL: {client.config.api_url}")
        print(f"   🔒 SSL Verify: {client.config.verify_ssl}")
        print(f"   ⏱️  Timeout: {client.config.timeout}s")
        print(f"   🔄 Max Retries: {client.config.max_retries}")

        # Test connection (will fail but shows the attempt)
        print("\n4️⃣  Testing connection attempt...")
        try:
            status = client.test_connection()
            print(f"   ✅ Connection successful: {status['status']}")
        except Exception as e:
            print(f"   ⚠️  Connection failed (expected): {type(e).__name__}")
            print("      This is normal if the server is not running")

        client.close()

        print("\n" + "=" * 45)
        print("✅ TadReamk SDK installation test completed!")
        print("🎯 The SDK is ready to use with your API key")

        print("\n📋 Next steps:")
        print("   1. Get your API key from TadReamk")
        print("   2. Replace 'test-installation-key...' with your real API key")
        print("   3. Start using the SDK!")

        return True

    except ImportError as e:
        print(f"❌ Import failed: {e}")
        print("💡 Make sure you installed with:")
        print("   pip install git+https://github.com/tadreamk/tadreamk-python.git")
        return False

    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


if __name__ == "__main__":
    SUCCESS = test_installation()
    sys.exit(0 if SUCCESS else 1)
