#!/usr/bin/env python3
"""
Test script for OpenAI API integration
"""

import sys
import os
sys.path.append('src')

from llm_integration import LLMAnalyzer

def test_openai_integration():
    """Test the OpenAI API integration"""
    
    print("🧪 Testing OpenAI API Integration...")
    
    # Initialize the analyzer with OpenAI
    analyzer = LLMAnalyzer()
    # Use environment variable for API key
    openai_key = os.getenv('OPENAI_API_KEY')
    if not openai_key:
        print("❌ OPENAI_API_KEY environment variable not set")
        print("Please set it with: export OPENAI_API_KEY='your-key-here'")
        return False
    analyzer.set_openai_api_key(openai_key)
    
    # Test if it's configured
    print(f"✅ Analyzer configured: {analyzer.is_configured()}")
    print(f"🔑 Using OpenAI API: {not analyzer.use_gemini}")
    
    # Test a simple prompt
    test_messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello! Please respond with a brief explanation of what operating system scheduling algorithms are."}
    ]
    
    print("\n📤 Sending test prompt to OpenAI...")
    try:
        response = analyzer._call_openai(test_messages)
        print("✅ OpenAI API Response:")
        print("-" * 50)
        print(response[:500] + "..." if len(response) > 500 else response)
        print("-" * 50)
        
        if "Error" in response:
            print("❌ Error in OpenAI API call")
            return False
        else:
            print("✅ OpenAI API integration working correctly!")
            return True
            
    except Exception as e:
        print(f"❌ Error testing OpenAI API: {e}")
        return False

if __name__ == "__main__":
    success = test_openai_integration()
    if success:
        print("\n🎉 OpenAI integration test passed!")
        print("🚀 You can now run the main application with: python run_app.py")
    else:
        print("\n❌ OpenAI integration test failed!")
        print("Please check your internet connection and API key.") 