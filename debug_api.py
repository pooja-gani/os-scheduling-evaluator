#!/usr/bin/env python3
"""
Debug script to test API configuration
"""

import sys
import os
sys.path.append('src')

from llm_integration import LLMAnalyzer

def debug_api():
    """Debug the API configuration"""
    
    print("🔍 Debugging API Configuration...")
    
    # Initialize the analyzer
    analyzer = LLMAnalyzer()
    
    print(f"✅ Analyzer configured: {analyzer.is_configured()}")
    print(f"🔑 OpenAI API key: {'Set' if analyzer.openai_api_key else 'Not set'}")
    print(f"🔑 Gemini API key: {'Set' if analyzer.gemini_api_key else 'Not set'}")
    print(f"🤖 Using Gemini: {analyzer.use_gemini}")
    print(f"📝 Model: {analyzer.model}")
    
    # Test OpenAI directly
    print("\n📤 Testing OpenAI API directly...")
    try:
        from openai import OpenAI
        client = OpenAI(api_key=analyzer.openai_api_key)
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Say 'OpenAI working'"}],
            max_tokens=50
        )
        
        result = response.choices[0].message.content
        print(f"✅ OpenAI direct test: {result}")
        
    except Exception as e:
        print(f"❌ OpenAI direct test failed: {e}")
    
    # Test the analyzer's OpenAI method
    print("\n📤 Testing analyzer's OpenAI method...")
    try:
        result = analyzer._call_openai([
            {"role": "user", "content": "Say 'OpenAI working'"}
        ])
        print(f"✅ Analyzer OpenAI test: {result}")
        
    except Exception as e:
        print(f"❌ Analyzer OpenAI test failed: {e}")
    
    # Test the main LLM call
    print("\n📤 Testing main LLM call...")
    try:
        result = analyzer._call_llm([
            {"role": "user", "content": "Say 'LLM working'"}
        ])
        print(f"✅ Main LLM test: {result}")
        
    except Exception as e:
        print(f"❌ Main LLM test failed: {e}")

if __name__ == "__main__":
    debug_api() 