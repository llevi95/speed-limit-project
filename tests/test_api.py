"""
Test script to diagnose API issues
"""
import os
from dotenv import load_dotenv
from anthropic import Anthropic

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv('ANTHROPIC_API_KEY')

print(f"API Key present: {bool(api_key)}")
print(f"API Key starts with: {api_key[:15] if api_key else 'N/A'}...")
print(f"API Key length: {len(api_key) if api_key else 0}")
print()

# Try to make a simple API call
if api_key:
    try:
        client = Anthropic(api_key=api_key)
        print("Testing API connection...")

        # Try different model versions
        models_to_test = [
            "claude-3-5-sonnet-20241022",   # Attempted in code
            "claude-3-5-sonnet-20240620",   # Earlier Sonnet 3.5
            "claude-3-opus-20240229",       # Claude 3 Opus
            "claude-3-sonnet-20240229",     # Claude 3 Sonnet
            "claude-3-haiku-20240307",      # Claude 3 Haiku
        ]

        for model in models_to_test:
            try:
                print(f"\nTrying model: {model}")
                message = client.messages.create(
                    model=model,
                    max_tokens=100,
                    messages=[
                        {"role": "user", "content": "Say hello"}
                    ]
                )
                print(f"✓ Model {model} works!")
                print(f"Response: {message.content[0].text}")
                break
            except Exception as e:
                print(f"✗ Model {model} failed: {str(e)[:100]}")

    except Exception as e:
        print(f"✗ API call failed!")
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
else:
    print("✗ No API key found in environment")
