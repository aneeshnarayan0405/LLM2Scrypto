#!/usr/bin/env python3
"""
Setup helper for Scrypto LLM POC
Provides guidance for getting a Gemini API key and setting up the environment.
"""

import os
import sys
from pathlib import Path

def print_header():
    print("🔗 Scrypto LLM POC Setup Helper")
    print("=" * 50)

def check_gemini_api_key():
    """Check if Gemini API key is configured."""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    # Check environment variable
    api_key = os.getenv('GEMINI_API_KEY')
    if api_key and api_key != 'your_gemini_api_key_here':
        print("✅ Gemini API key found in environment")
        return True
    
    # Check .env file
    if env_file.exists():
        with open(env_file, 'r') as f:
            content = f.read()
            if 'GEMINI_API_KEY=' in content and 'your_gemini_api_key_here' not in content:
                print("✅ Gemini API key found in .env file")
                return True
    
    return False

def show_gemini_setup_instructions():
    """Show instructions for getting a Gemini API key."""
    print("\n🔑 Getting a Free Gemini API Key:")
    print("-" * 40)
    print("1. Go to: https://aistudio.google.com/app/apikey")
    print("2. Sign in with your Google account")
    print("3. Click 'Create API Key'")
    print("4. Copy the generated API key")
    print("5. Add it to your .env file:")
    print("   GEMINI_API_KEY=your_actual_api_key_here")
    print("\n📝 Note: Gemini API has a generous free tier!")
    print("   • 15 requests per minute")
    print("   • 1,500 requests per day")
    print("   • 1 million tokens per minute")

def setup_env_file():
    """Create .env file from template."""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists() and env_example.exists():
        with open(env_example, 'r') as f:
            content = f.read()
        
        with open(env_file, 'w') as f:
            f.write(content)
        
        print(f"✅ Created .env file from template")
        return True
    
    return False

def check_dependencies():
    """Check if required Python packages are installed."""
    try:
        import google.generativeai
        print("✅ google-generativeai package installed")
        return True
    except ImportError:
        print("❌ google-generativeai package not installed")
        print("   Run: pip install -r requirements.txt")
        return False

def main():
    print_header()
    
    # Check current status
    has_api_key = check_gemini_api_key()
    has_deps = check_dependencies()
    
    if has_api_key and has_deps:
        print("\n🎉 Setup complete! You're ready to run:")
        print("   make demo    # Run automation")
        print("   make ui      # Launch web interface")
        return
    
    print("\n🔧 Setup needed:")
    
    if not has_deps:
        print("\n1. Install dependencies:")
        print("   pip install -r requirements.txt")
    
    if not has_api_key:
        setup_env_file()
        show_gemini_setup_instructions()
        
        print("\n2. After getting your API key, add it to .env:")
        env_file = Path(".env")
        if env_file.exists():
            print(f"   Edit: {env_file.absolute()}")
        else:
            print("   Create .env file with: GEMINI_API_KEY=your_key_here")
    
    print("\n3. Then run the demo:")
    print("   make demo")

if __name__ == "__main__":
    main()