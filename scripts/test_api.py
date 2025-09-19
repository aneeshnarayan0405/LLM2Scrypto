#!/usr/bin/env python3
"""
Quick test script to verify Gemini API integration works.
"""

import os
import sys
from pathlib import Path

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("⚠️  python-dotenv not installed (optional)")

def test_gemini_api():
    """Test basic Gemini API functionality."""
    print("🧪 Testing Gemini API Integration")
    print("-" * 40)
    
    # Check API key
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key or api_key == 'your_gemini_api_key_here':
        print("❌ Gemini API key not found")
        print("   Set GEMINI_API_KEY environment variable")
        return False
    
    print("✅ API key found")
    
    # Test import
    try:
        import google.generativeai as genai
        print("✅ google-generativeai imported")
    except ImportError:
        print("❌ google-generativeai not installed")
        print("   Run: pip install google-generativeai")
        return False
    
    # Test API connection
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Simple test prompt
        response = model.generate_content("Say 'Hello from Gemini!' and nothing else.")
        
        if response and response.text:
            print(f"✅ API test successful: {response.text.strip()}")
            return True
        else:
            print("❌ API test failed: Empty response")
            return False
            
    except Exception as e:
        print(f"❌ API test failed: {str(e)}")
        return False

def test_scrypto_generation():
    """Test Scrypto code generation specifically."""
    print("\n🦀 Testing Scrypto Code Generation")
    print("-" * 40)
    
    try:
        from auto_gen import ScryptoLLMGenerator
        
        generator = ScryptoLLMGenerator()
        print("✅ ScryptoLLMGenerator initialized")
        
        # Test simple generation
        prompt = "Create a very simple Scrypto blueprint that just returns Hello World"
        print(f"📝 Testing prompt: {prompt}")
        
        code = generator.generate_blueprint(prompt)
        
        if code and "use scrypto::prelude::*;" in code:
            print("✅ Generated code contains Scrypto imports")
            print(f"📄 Code length: {len(code)} characters")
            
            # Show first few lines
            lines = code.split('\n')[:5]
            print("📋 First few lines:")
            for line in lines:
                print(f"   {line}")
            
            return True
        else:
            print("❌ Generated code doesn't look like Scrypto")
            print(f"📄 Response: {code[:200]}...")
            return False
            
    except Exception as e:
        print(f"❌ Generation test failed: {str(e)}")
        return False

def main():
    print("🔗 Scrypto LLM POC - API Test")
    print("=" * 50)
    
    # Test basic API
    api_works = test_gemini_api()
    
    if api_works:
        # Test Scrypto generation
        generation_works = test_scrypto_generation()
        
        if generation_works:
            print("\n🎉 All tests passed! Ready for full demo:")
            print("   python scripts/auto_gen.py")
            print("   streamlit run ui/ui.py")
        else:
            print("\n⚠️  API works but Scrypto generation needs debugging")
    else:
        print("\n❌ API setup needed. Run setup helper:")
        print("   python scripts/setup_helper.py")

if __name__ == "__main__":
    main()