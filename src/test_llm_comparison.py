#!/usr/bin/env python3

"""
Test script to debug LLM comparison analysis functionality
"""

import sys
import traceback
from llm_integration import LLMAnalyzer
from scheduling_algorithms import fcfs_scheduler, sjf_scheduler, round_robin_scheduler

def test_llm_comparison():
    """Test the LLM comparison functionality"""
    
    print("🔧 Testing LLM Comparison Analysis")
    print("=" * 50)
    
    # Create sample processes
    processes = [
        {'pid': 'P1', 'arrival': 0, 'burst': 4},
        {'pid': 'P2', 'arrival': 1, 'burst': 3},
        {'pid': 'P3', 'arrival': 2, 'burst': 1}
    ]
    
    print("📄 Sample processes:")
    for p in processes:
        print(f"  {p}")
    
    # Run algorithms
    print("\n🔄 Running scheduling algorithms...")
    results = {}
    
    try:
        results['FCFS'] = fcfs_scheduler(processes)
        results['SJF'] = sjf_scheduler(processes)
        results['Round Robin'] = round_robin_scheduler(processes, 2)
        
        print("✅ Algorithms completed successfully")
        print(f"📊 Results keys: {list(results.keys())}")
        
        # Show sample metrics
        for algo, result in results.items():
            print(f"  {algo}: Avg WT = {result['avg_waiting_time']:.2f}")
        
    except Exception as e:
        print(f"❌ Algorithm execution failed: {e}")
        traceback.print_exc()
        return False
    
    # Test LLM analyzer
    print("\n🤖 Testing LLM Analyzer...")
    
    try:
        analyzer = LLMAnalyzer()
        print(f"🔑 OpenAI Key configured: {analyzer.openai_api_key is not None}")
        print(f"🔑 Gemini Key configured: {analyzer.gemini_api_key is not None}")
        print(f"🔄 Using Gemini: {analyzer.use_gemini}")
        print(f"✅ Is configured: {analyzer.is_configured()}")
        
        # Test simple LLM call first
        print("\n🧪 Testing simple LLM call...")
        test_response = analyzer._call_llm([
            {"role": "user", "content": "Say 'Hello, test successful!' if you can see this."}
        ])
        
        print(f"📝 Test response (first 100 chars): {test_response[:100]}...")
        
        if "test successful" in test_response.lower() or "hello" in test_response.lower():
            print("✅ Basic LLM call works!")
        else:
            print("⚠️ LLM response unexpected:", test_response[:200])
        
        # Test comparison analysis
        print("\n🔬 Testing comparison analysis...")
        analysis = analyzer.compare_algorithms(results)
        
        print(f"📝 Analysis length: {len(analysis) if analysis else 0}")
        print(f"📝 Analysis preview: {analysis[:200] if analysis else 'None'}...")
        
        if analysis and len(analysis) > 50:
            print("✅ Comparison analysis generated successfully!")
            return True
        else:
            print("❌ Comparison analysis failed or too short")
            return False
            
    except Exception as e:
        print(f"❌ LLM test failed: {e}")
        traceback.print_exc()
        return False

def test_api_providers():
    """Test both API providers"""
    
    print("\n🔄 Testing both API providers...")
    print("=" * 50)
    
    analyzer = LLMAnalyzer()
    
    # Test OpenAI
    print("\n🧪 Testing OpenAI...")
    import os
    openai_key = os.getenv('OPENAI_API_KEY')
    if openai_key:
        analyzer.set_openai_api_key(openai_key)
        analyzer.use_gemini = False
    else:
        print("⚠️ OPENAI_API_KEY environment variable not set")
    
    openai_response = analyzer._call_llm([
        {"role": "user", "content": "Say 'OpenAI working' if you can see this."}
    ])
    print(f"🤖 OpenAI response: {openai_response[:100]}...")
    
    # Test Gemini
    print("\n🧪 Testing Gemini...")
    gemini_key = os.getenv('GEMINI_API_KEY')
    if gemini_key:
        analyzer.set_gemini_api_key(gemini_key)
        analyzer.use_gemini = True
    else:
        print("⚠️ GEMINI_API_KEY environment variable not set")
    
    gemini_response = analyzer._call_llm([
        {"role": "user", "content": "Say 'Gemini working' if you can see this."}
    ])
    print(f"🤖 Gemini response: {gemini_response[:100]}...")

if __name__ == "__main__":
    print("🚀 Starting LLM Comparison Analysis Test\n")
    
    # Test API providers
    test_api_providers()
    
    # Test comparison functionality
    success = test_llm_comparison()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 Test completed successfully!")
    else:
        print("❌ Test failed - check the output above for details")
    
    print("=" * 50)
