"""
Basic usage examples for TadReamk SDK.

This example demonstrates the fundamental usage patterns of the TadReamk
Python SDK, including client initialization, configuration, and basic
API operations.
"""

import os
import tadreamk
from tadreamk.exceptions import TadReamkError


def example_basic_initialization():
    """Example: Basic client initialization with API key."""
    print("=== Basic Client Initialization ===")

    # Method 1: Direct API key
    client = tadreamk.TadReamk(api_key="your-api-key-here")
    print(f"Client initialized: {client}")

    # Test the connection
    try:
        result = client.test_connection()
        print(f"Connection test: {result['status']}")
        if result['status'] == 'connected':
            print(f"API Version: {result.get('api_version', 'unknown')}")
    except TadReamkError as e:
        print(f"Connection test failed: {e}")

    # Clean up
    client.close()


def example_environment_configuration():
    """Example: Using environment variables for configuration."""
    print("\n=== Environment Variable Configuration ===")

    # Set environment variable (in practice, set this in your shell or .env file)
    os.environ['TADREAMK_API_KEY'] = 'your-api-key-here'

    # Client will automatically load from environment
    try:
        client = tadreamk.TadReamk()
        print("Client initialized from environment variables")

        # Get API information
        try:
            api_info = client.get_api_info()
            print(f"API Name: {api_info.get('name', 'TadReamk API')}")
            print(f"API Version: {api_info.get('version', 'unknown')}")
        except TadReamkError as e:
            print(f"Failed to get API info: {e}")

        client.close()

    except TadReamkError as e:
        print(f"Failed to initialize client: {e}")


def example_custom_configuration():
    """Example: Using custom configuration objects."""
    print("\n=== Custom Configuration ===")

    # Create custom configuration
    config = tadreamk.TadReamkConfig(
        api_key="your-api-key-here",
        base_url="https://api.tadreamk.com",  # Custom API endpoint
        timeout=60,  # 60 second timeout
        max_retries=5,  # Retry failed requests up to 5 times
        enable_logging=True,  # Enable request/response logging
        log_level="DEBUG"
    )

    # Initialize client with custom config
    client = tadreamk.TadReamk(config=config)
    print(f"Client with custom config: {client}")

    # Show configuration
    print("Configuration:")
    config_dict = config.to_dict()
    for key, value in config_dict.items():
        print(f"  {key}: {value}")

    client.close()


def example_context_manager():
    """Example: Using client as a context manager."""
    print("\n=== Context Manager Usage ===")

    # Use client as context manager for automatic cleanup
    with tadreamk.TadReamk(api_key="your-api-key-here") as client:
        print("Client automatically managed with context manager")

        # Test connection
        try:
            result = client.test_connection()
            print(f"Connection status: {result['status']}")
        except TadReamkError as e:
            print(f"Connection error: {e}")

        # List available services
        services = client.list_services()
        print(f"Available services: {services}")

    # Client is automatically closed when exiting the context


def example_temporary_configuration():
    """Example: Temporarily modifying configuration."""
    print("\n=== Temporary Configuration Changes ===")

    client = tadreamk.TadReamk(api_key="your-api-key-here")
    print(f"Default timeout: {client.config.timeout} seconds")

    # Temporarily change timeout for specific operations
    with client.configure(timeout=120):
        print(f"Temporary timeout: {client.config.timeout} seconds")

        # Make API calls with longer timeout
        try:
            result = client.test_connection()
            print(f"Connection test with extended timeout: {result['status']}")
        except TadReamkError as e:
            print(f"Connection error: {e}")

    # Configuration is restored
    print(f"Restored timeout: {client.config.timeout} seconds")

    client.close()


def example_error_handling():
    """Example: Proper error handling."""
    print("\n=== Error Handling ===")

    try:
        # Try to initialize with invalid API key
        client = tadreamk.TadReamk(api_key="invalid-key")

    except tadreamk.TadReamkAuthenticationError as e:
        print(f"Authentication error: {e}")

    except tadreamk.TadReamkConfigurationError as e:
        print(f"Configuration error: {e}")

    except TadReamkError as e:
        print(f"General TadReamk error: {e}")

    except Exception as e:
        print(f"Unexpected error: {e}")

    # Example with valid client but API errors
    try:
        client = tadreamk.TadReamk(api_key="your-api-key-here")

        # This might fail if API is down or key is invalid
        api_info = client.get_api_info()
        print(f"API Info: {api_info}")

    except tadreamk.TadReamkConnectionError as e:
        print(f"Connection error: {e}")

    except tadreamk.TadReamkAPIError as e:
        print(f"API error: {e}")
        print(f"Status code: {e.status_code}")
        print(f"Response data: {e.response_data}")

    except TadReamkError as e:
        print(f"TadReamk error: {e}")

    finally:
        # Always clean up
        if 'client' in locals():
            client.close()


def example_configuration_from_file():
    """Example: Loading configuration from .env file."""
    print("\n=== Configuration from .env File ===")

    # Create a sample .env file content (in practice, create actual .env file)
    env_content = """
# TadReamk API Configuration
TADREAMK_API_KEY=your-api-key-here
TADREAMK_BASE_URL=https://api.tadreamk.com
TADREAMK_TIMEOUT=30
TADREAMK_MAX_RETRIES=3
TADREAMK_VERIFY_SSL=true
"""
    print("Sample .env file content:")
    print(env_content)

    # Load configuration from environment
    try:
        config = tadreamk.load_config_from_env()
        client = tadreamk.TadReamk(config=config)
        print("Client initialized from .env file configuration")
        client.close()

    except TadReamkError as e:
        print(f"Failed to load config from .env: {e}")


def main():
    """Run all examples."""
    print("TadReamk SDK - Basic Usage Examples")
    print("=" * 50)

    try:
        example_basic_initialization()
        example_environment_configuration()
        example_custom_configuration()
        example_context_manager()
        example_temporary_configuration()
        example_error_handling()
        example_configuration_from_file()

    except KeyboardInterrupt:
        print("\nExamples interrupted by user")
    except Exception as e:
        print(f"\nUnexpected error in examples: {e}")

    print("\n" + "=" * 50)
    print("Examples completed!")


if __name__ == "__main__":
    main()
