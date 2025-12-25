#!/usr/bin/env python3
"""
Test Deep Research with Tavily API
Verifies that deep research functionality works with the Tavily API key.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from deep_search_reasoning import DeepSearchReasoning
from memory_integration import MemoryIndexIntegration

def test_tavily_connection():
    """Test Tavily API connection"""
    print("=" * 60)
    print("Testing Tavily API Connection")
    print("=" * 60)
    
    tavily_key = os.getenv("TAVILY_API_KEY")
    if not tavily_key:
        print("❌ TAVILY_API_KEY not found in .env file")
        return False
    
    print(f"✅ TAVILY_API_KEY found: {tavily_key[:20]}...")
    
    try:
        from tavily import TavilyClient
        client = TavilyClient(api_key=tavily_key)
        
        # Test search
        print("\n🔍 Testing web search...")
        results = client.search(
            query="gymnastics back handspring proper technique",
            search_depth="basic",
            max_results=3
        )
        
        print(f"✅ Search successful! Found {len(results.get('results', []))} results")
        
        if results.get("results"):
            print("\n📄 Sample result:")
            first_result = results["results"][0]
            print(f"   Title: {first_result.get('title', 'N/A')}")
            print(f"   URL: {first_result.get('url', 'N/A')}")
            print(f"   Content preview: {first_result.get('content', '')[:100]}...")
        
        return True
        
    except ImportError:
        print("❌ tavily-python not installed")
        print("   Install with: pip install tavily-python")
        return False
    except Exception as e:
        print(f"❌ Tavily API test failed: {e}")
        return False


def test_deep_search_reasoning():
    """Test DeepSearchReasoning with Tavily"""
    print("\n" + "=" * 60)
    print("Testing DeepSearchReasoning")
    print("=" * 60)
    
    try:
        deep_search = DeepSearchReasoning(llm_instance=None)
        
        print("\n🔍 Researching technique: back_handspring")
        research = deep_search.research_technique(
            technique="back_handspring",
            sport="gymnastics",
            user_requests=["landing bend angles", "knee straightness"]
        )
        
        print(f"✅ Research complete!")
        print(f"   Queries: {len(research.get('research_queries', []))}")
        print(f"   Results: {len(research.get('web_search_results', []))}")
        print(f"   Key metrics: {len(research.get('key_metrics', []))}")
        
        if research.get("web_search_results"):
            print("\n📄 Sample research result:")
            first_result = research["web_search_results"][0]
            print(f"   Title: {first_result.get('title', 'N/A')}")
            print(f"   Content: {first_result.get('content', '')[:150]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ DeepSearchReasoning test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_memory_integration_with_deep_research():
    """Test MemoryIndexIntegration with deep research"""
    print("\n" + "=" * 60)
    print("Testing Memory Integration with Deep Research")
    print("=" * 60)
    
    try:
        memory = MemoryIndexIntegration(
            use_deep_research=True,
            llm_instance=None
        )
        
        print("\n📋 Testing standards comparison with deep research...")
        comparison = memory.compare_to_standards(
            technique="bb_back_handspring",
            metrics={
                "landing_knee_bend": 99.5,
                "knee_straightness": 0.28,
                "height_off_floor": 0.35
            },
            use_deep_research=True
        )
        
        print(f"✅ Comparison complete!")
        print(f"   Standards checked: {comparison.get('standards_checked', False)}")
        print(f"   All met: {comparison.get('all_met', False)}")
        print(f"   Gaps: {len(comparison.get('gaps', []))}")
        
        if comparison.get("deep_research"):
            deep_research = comparison["deep_research"]
            print(f"\n🔬 Deep Research:")
            print(f"   Web results: {len(deep_research.get('web_search_results', []))}")
            print(f"   Key metrics: {len(deep_research.get('key_metrics', []))}")
        
        if comparison.get("llm_insights"):
            llm_insights = comparison["llm_insights"]
            print(f"\n🧠 LLM Insights:")
            print(f"   Root causes: {len(llm_insights.get('root_causes', []))}")
            print(f"   Recommendations: {len(llm_insights.get('recommendations', []))}")
        
        return True
        
    except Exception as e:
        print(f"❌ Memory integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("🧪 Testing Deep Research Integration\n")
    
    # Test 1: Tavily connection
    tavily_ok = test_tavily_connection()
    
    # Test 2: Deep search reasoning
    if tavily_ok:
        deep_search_ok = test_deep_search_reasoning()
    else:
        deep_search_ok = False
    
    # Test 3: Memory integration
    if deep_search_ok:
        memory_ok = test_memory_integration_with_deep_research()
    else:
        memory_ok = False
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    print(f"Tavily Connection: {'✅ PASS' if tavily_ok else '❌ FAIL'}")
    print(f"Deep Search Reasoning: {'✅ PASS' if deep_search_ok else '❌ FAIL'}")
    print(f"Memory Integration: {'✅ PASS' if memory_ok else '❌ FAIL'}")
    print("=" * 60)
    
    if all([tavily_ok, deep_search_ok, memory_ok]):
        print("\n✅ All tests passed! Deep research is working correctly.")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")






