#!/usr/bin/env python3
"""
Test script for Gemini API integration
"""

import sys
import os
sys.path.append('src')

from llm_integration import LLMAnalyzer

def test_gemini_integration():
    """Test the Gemini API integration"""
    
    print("🧪 Testing Gemini API Integration...")
    
    # Initialize the analyzer with API key from environment
    analyzer = LLMAnalyzer()
    gemini_key = os.getenv('GEMINI_API_KEY')
    if not gemini_key:
        print("❌ GEMINI_API_KEY environment variable not set")
        print("Please set it with: export GEMINI_API_KEY='your-key-here'")
        return False
    analyzer.set_gemini_api_key(gemini_key)
    
    # Test if it's configured
    print(f"✅ Analyzer configured: {analyzer.is_configured()}")
    print(f"🔑 Using Gemini API: {analyzer.use_gemini}")
    
    # Test a simple prompt
    test_prompt = "Hello! Please respond with a brief explanation of what operating system scheduling algorithms are."
    
    print("\n📤 Sending test prompt to Gemini...")
    try:
        response = analyzer._call_gemini(test_prompt)
        print("✅ Gemini API Response:")
        print("-" * 50)
        print(response[:500] + "..." if len(response) > 500 else response)
        print("-" * 50)
        
        if "Error" in response:
            print("❌ Error in Gemini API call")
            return False
        else:
            print("✅ Gemini API integration working correctly!")
            return True
            
    except Exception as e:
        print(f"❌ Error testing Gemini API: {e}")
        return False

if __name__ == "__main__":
    success = test_gemini_integration()
    if success:
        print("\n🎉 Gemini integration test passed!")
        print("🚀 You can now run the main application with: python run_app.py")
    else:
        print("\n❌ Gemini integration test failed!")
        print("Please check your internet connection and API key.") 