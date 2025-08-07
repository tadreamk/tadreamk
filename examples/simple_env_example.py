#!/usr/bin/env python3
"""
Simple example showing how to handle dev/prod IP addresses.
"""

import os
import sys
from pathlib import Path

# Add the parent directory to the path so we can import tadreamk
sys.path.insert(0, str(Path(__file__).parent.parent))

import tadreamk  # noqa: E402  # pylint: disable=wrong-import-position


def demo_environment_switching():
    """Demonstrate switching between development and production."""
    print("TadReamk SDK - Dev/Prod IP Address Configuration")
    print("=" * 55)

    # Simulate development environment
    print("\n🔧 DEVELOPMENT Environment:")
    os.environ.update({
        'TADREAMK_BASE_URL': 'http://192.168.1.100:8080',
        'TADREAMK_API_KEY': 'dev-key-12345678901234567890',
        'TADREAMK_VERIFY_SSL': 'false',
        'ENVIRONMENT': 'development'
    })

    dev_client = tadreamk.TadReamk()
    print(f"   📍 Server: {dev_client.config.api_url}")
    print(f"   🔒 SSL: {dev_client.config.verify_ssl}")
    print(f"   🔑 API Key: {dev_client.auth_handler.get_masked_key()}")
    dev_client.close()

    # Simulate production environment
    print("\n🚀 PRODUCTION Environment:")
    os.environ.update({
        'TADREAMK_BASE_URL': 'https://api.tadreamk.com',
        'TADREAMK_API_KEY': 'prod-key-12345678901234567890',
        'TADREAMK_VERIFY_SSL': 'true',
        'ENVIRONMENT': 'production'
    })

    prod_client = tadreamk.TadReamk()
    print(f"   📍 Server: {prod_client.config.api_url}")
    print(f"   🔒 SSL: {prod_client.config.verify_ssl}")
    print(f"   🔑 API Key: {prod_client.auth_handler.get_masked_key()}")
    prod_client.close()

    # Show direct configuration approach
    print("\n⚙️  DIRECT Configuration (Alternative):")

    # Development config
    dev_direct = tadreamk.TadReamk(
        api_key="dev-key-12345678901234567890",
        base_url="http://192.168.1.100:8080",
        verify_ssl=False
    )
    print(f"   🔧 Dev: {dev_direct.config.api_url}")

    # Production config
    prod_direct = tadreamk.TadReamk(
        api_key="prod-key-12345678901234567890",
        base_url="https://api.tadreamk.com",
        verify_ssl=True
    )
    print(f"   🚀 Prod: {prod_direct.config.api_url}")

    dev_direct.close()
    prod_direct.close()


def show_setup_instructions():
    """Show step-by-step setup instructions."""
    print("\n" + "=" * 55)
    print("📋 SETUP INSTRUCTIONS")
    print("=" * 55)

    print("""
🔧 FOR DEVELOPMENT:
1. Set environment variables:
   export TADREAMK_BASE_URL="http://192.168.1.100:8080"
   export TADREAMK_API_KEY="your-dev-api-key"
   export TADREAMK_VERIFY_SSL="false"

2. Or create .env.development file:
   TADREAMK_BASE_URL=http://192.168.1.100:8080
   TADREAMK_API_KEY=your-dev-api-key
   TADREAMK_VERIFY_SSL=false

🚀 FOR PRODUCTION:
1. Set environment variables:
   export TADREAMK_BASE_URL="https://api.tadreamk.com"
   export TADREAMK_API_KEY="your-prod-api-key"
   export TADREAMK_VERIFY_SSL="true"

2. Or create .env.production file:
   TADREAMK_BASE_URL=https://api.tadreamk.com
   TADREAMK_API_KEY=your-prod-api-key
   TADREAMK_VERIFY_SSL=true

🔄 SWITCHING ENVIRONMENTS:
Method 1 - Environment Variable:
   export ENVIRONMENT="development"  # or "production"
   python your_app.py

Method 2 - Load Specific .env File:
   config = tadreamk.load_config_from_env('.env.development')
   client = tadreamk.TadReamk(config=config)

Method 3 - Direct Configuration:
   if os.getenv('ENVIRONMENT') == 'production':
       client = tadreamk.TadReamk(
           api_key=os.getenv('API_KEY'),
           base_url="https://api.tadreamk.com"
       )
   else:
       client = tadreamk.TadReamk(
           api_key=os.getenv('API_KEY'),
           base_url="http://192.168.1.100:8080",
           verify_ssl=False
       )
""")


def show_deployment_examples():
    """Show deployment script examples."""
    print("""
📦 DEPLOYMENT EXAMPLES:

🔧 Development Script (deploy-dev.sh):
#!/bin/bash
export ENVIRONMENT=development
export TADREAMK_BASE_URL=http://192.168.1.100:8080
export TADREAMK_API_KEY=your-dev-key
export TADREAMK_VERIFY_SSL=false
python your_app.py

🚀 Production Script (deploy-prod.sh):
#!/bin/bash
export ENVIRONMENT=production
export TADREAMK_BASE_URL=https://api.tadreamk.com
export TADREAMK_API_KEY=$PROD_API_KEY  # From secure storage
export TADREAMK_VERIFY_SSL=true
python your_app.py

🐳 Docker Example:
# Development
docker run -e TADREAMK_BASE_URL=http://192.168.1.100:8080 your-app

# Production
docker run -e TADREAMK_BASE_URL=https://api.tadreamk.com your-app
""")


def main():
    """Run the demonstration."""
    try:
        demo_environment_switching()
        show_setup_instructions()
        show_deployment_examples()

        print("\n" + "=" * 55)
        print("✅ Complete! You now know how to handle dev/prod IPs")

    except Exception as e:
        print(f"❌ Error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
