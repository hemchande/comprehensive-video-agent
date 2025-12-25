#!/usr/bin/env python3
"""
Test Deep Research for Metric Discovery
Tests the deep research functionality in isolation to understand what metrics
are required based on user queries using web search and reasoning.
"""

import os
import sys
import json
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from deep_search_reasoning import DeepSearchReasoning
from memory_integration import MemoryIndexIntegration

def print_section(title: str, width: int = 80):
    """Print a formatted section header"""
    print("\n" + "=" * width)
    print(f"  {title}")
    print("=" * width)


def print_subsection(title: str):
    """Print a formatted subsection header"""
    print(f"\n{'─' * 60}")
    print(f"  {title}")
    print(f"{'─' * 60}")


def test_deep_research_metric_discovery(
    user_query: str,
    technique: Optional[str] = None,
    sport: str = "gymnastics"
):
    """
    Test deep research to discover metrics from user query.
    
    Args:
        user_query: User's request (e.g., "I want to track height and improve landing")
        technique: Optional technique name
        sport: Sport name (default: gymnastics)
    """
    print_section("DEEP RESEARCH METRIC DISCOVERY TEST")
    
    print(f"\n📝 User Query: \"{user_query}\"")
    if technique:
        print(f"🤸 Technique: {technique}")
    print(f"🏃 Sport: {sport}")
    
    # Initialize deep search
    print_subsection("Initializing Deep Search")
    try:
        deep_search = DeepSearchReasoning()
        print("✅ DeepSearchReasoning initialized")
        print(f"   Tavily available: {deep_search.tavily_client is not None}")
    except Exception as e:
        print(f"❌ Failed to initialize DeepSearchReasoning: {e}")
        return
    
    # Step 1: Generate research queries
    print_subsection("Step 1: Generating Research Queries")
    
    # Extract what user wants to track/improve
    track_keywords = []
    improve_keywords = []
    
    query_lower = user_query.lower()
    if "track" in query_lower or "monitor" in query_lower or "measure" in query_lower:
        # Extract what to track
        import re
        track_matches = re.findall(r"(?:track|monitor|measure)\s+([^,\.]+)", query_lower)
        track_keywords = [m.strip() for m in track_matches]
    
    if "improve" in query_lower or "better" in query_lower or "fix" in query_lower:
        # Extract what to improve
        improve_matches = re.findall(r"(?:improve|better|fix|work on)\s+([^,\.]+)", query_lower)
        improve_keywords = [m.strip() for m in improve_matches]
    
    # Build research queries
    research_queries = []
    
    if technique:
        research_queries.append(f"{technique} technique metrics and biomechanics")
        research_queries.append(f"{technique} performance analysis key metrics")
    
    for keyword in track_keywords:
        research_queries.append(f"{sport} {keyword} measurement metrics")
        research_queries.append(f"{keyword} biomechanics analysis")
    
    for keyword in improve_keywords:
        research_queries.append(f"{sport} {keyword} improvement techniques")
        research_queries.append(f"{keyword} common errors and corrections")
    
    if not research_queries:
        research_queries.append(f"{sport} technique analysis metrics")
        research_queries.append(f"{sport} performance evaluation key measurements")
    
    print(f"Generated {len(research_queries)} research queries:")
    for i, query in enumerate(research_queries, 1):
        print(f"   {i}. {query}")
    
    # Step 2: Perform web search
    print_subsection("Step 2: Performing Web Search")
    
    search_results = []
    for query in research_queries[:3]:  # Limit to 3 queries for testing
        print(f"\n🔍 Searching: \"{query}\"")
        try:
            if deep_search.tavily_client:
                result = deep_search.tavily_client.search(
                    query=query,
                    search_depth="advanced",
                    max_results=5
                )
                search_results.append({
                    "query": query,
                    "results": result.get("results", []),
                    "result_count": len(result.get("results", []))
                })
                print(f"   ✅ Found {len(result.get('results', []))} results")
                
                # Show top 2 results
                for idx, res in enumerate(result.get("results", [])[:2], 1):
                    print(f"      {idx}. {res.get('title', 'No title')[:60]}...")
                    print(f"         URL: {res.get('url', 'N/A')[:70]}...")
            else:
                print(f"   ⚠️  Tavily not available - skipping search")
        except Exception as e:
            print(f"   ❌ Search failed: {e}")
    
    # Step 3: Extract key metrics from search results
    print_subsection("Step 3: Extracting Metrics from Search Results")
    
    extracted_metrics = []
    metric_keywords = [
        "height", "velocity", "acceleration", "force", "angle", "bend",
        "extension", "rotation", "alignment", "stiffness", "landing",
        "impact", "flight", "takeoff", "landing", "knee", "hip", "shoulder"
    ]
    
    for search_result in search_results:
        for result in search_result.get("results", []):
            content = result.get("content", "").lower()
            title = result.get("title", "").lower()
            
            # Look for metric mentions
            for keyword in metric_keywords:
                if keyword in content or keyword in title:
                    metric_name = keyword.replace("_", " ").title()
                    if metric_name not in extracted_metrics:
                        extracted_metrics.append(metric_name)
    
    print(f"Extracted {len(extracted_metrics)} potential metrics:")
    for metric in extracted_metrics[:10]:
        print(f"   - {metric}")
    
    # Step 4: Use LLM reasoning to synthesize findings
    print_subsection("Step 4: LLM Reasoning for Metric Synthesis")
    
    # Build prompt for LLM reasoning
    prompt = build_metric_discovery_prompt(
        user_query=user_query,
        technique=technique,
        sport=sport,
        search_results=search_results,
        extracted_metrics=extracted_metrics,
        track_keywords=track_keywords,
        improve_keywords=improve_keywords
    )
    
    print("\n📋 Generated Prompt for LLM:")
    print("-" * 60)
    print(prompt[:500] + "..." if len(prompt) > 500 else prompt)
    print("-" * 60)
    
    # Try to call LLM for reasoning
    print("\n🤖 Calling LLM for reasoning...")
    try:
        # Build research findings structure
        research_findings = {
            "technique": technique or "gymnastics",
            "sport": sport,
            "web_search_results": []
        }
        
        # Add search results
        for sr in search_results:
            research_findings["web_search_results"].extend(sr.get("results", []))
        
        # Call synthesis method
        reasoning_result = deep_search._synthesize_with_llm(research_findings)
        
        if reasoning_result:
            print("✅ LLM reasoning completed")
            print(f"\n📊 Reasoning Result:")
            print(json.dumps(reasoning_result, indent=2)[:500] + "...")
            
            # Extract key metrics from reasoning
            key_metrics = reasoning_result.get("key_metrics", [])
            if key_metrics:
                print(f"\n✅ LLM discovered {len(key_metrics)} key metrics:")
                for metric in key_metrics[:5]:
                    print(f"   - {metric}")
        else:
            print("⚠️  LLM reasoning not available (no API key or LLM instance)")
            print("   Using rule-based metric extraction instead")
    except Exception as e:
        print(f"⚠️  LLM reasoning failed: {e}")
        print("   Using rule-based metric extraction instead")
    
    # Step 5: Final metric list
    print_subsection("Step 5: Final Discovered Metrics")
    
    # Combine extracted metrics with base metrics
    base_metrics = [
        "height off floor",
        "impact force",
        "landing bend angles",
        "knee straightness"
    ]
    
    final_metrics = []
    
    # Add metrics from user query
    if "height" in query_lower:
        final_metrics.append("height off floor")
    if "impact" in query_lower or "force" in query_lower:
        final_metrics.append("impact force")
    if "landing" in query_lower or "bend" in query_lower:
        final_metrics.append("landing bend angles")
    if "knee" in query_lower or "straight" in query_lower:
        final_metrics.append("knee straightness")
    
    # Add metrics from search results
    for metric in extracted_metrics:
        normalized = metric.lower().replace(" ", "_")
        if normalized not in [m.replace(" ", "_") for m in final_metrics]:
            final_metrics.append(metric.lower())
    
    # Ensure base metrics are included
    for base in base_metrics:
        if base not in final_metrics:
            final_metrics.append(base)
    
    print(f"\n✅ Final Metrics to Track ({len(final_metrics)} total):")
    for i, metric in enumerate(final_metrics, 1):
        print(f"   {i}. {metric}")
    
    # Step 6: Summary
    print_section("SUMMARY")
    
    print(f"\n📝 User Query: \"{user_query}\"")
    print(f"🔍 Research Queries: {len(research_queries)}")
    print(f"🌐 Web Search Results: {sum(sr['result_count'] for sr in search_results)}")
    print(f"📊 Extracted Metrics: {len(extracted_metrics)}")
    print(f"✅ Final Metrics: {len(final_metrics)}")
    print(f"\n📋 Metrics List:")
    for metric in final_metrics:
        print(f"   • {metric}")
    
    return {
        "user_query": user_query,
        "technique": technique,
        "research_queries": research_queries,
        "search_results": search_results,
        "extracted_metrics": extracted_metrics,
        "final_metrics": final_metrics
    }


def build_metric_discovery_prompt(
    user_query: str,
    technique: Optional[str],
    sport: str,
    search_results: List[Dict[str, Any]],
    extracted_metrics: List[str],
    track_keywords: List[str],
    improve_keywords: List[str]
) -> str:
    """
    Build a prompt for LLM reasoning about metric discovery.
    
    This is the key prompt that guides the LLM to reason about what metrics
    should be tracked based on user query and research findings.
    """
    prompt = f"""You are an expert sports biomechanics analyst specializing in {sport} technique analysis.

**TASK**: Analyze the user's request and research findings to determine what specific metrics should be tracked for performance analysis.

**USER REQUEST**: "{user_query}"

"""
    
    if technique:
        prompt += f"**TECHNIQUE**: {technique}\n\n"
    
    if track_keywords:
        prompt += f"**USER WANTS TO TRACK**: {', '.join(track_keywords)}\n\n"
    
    if improve_keywords:
        prompt += f"**USER WANTS TO IMPROVE**: {', '.join(improve_keywords)}\n\n"
    
    prompt += f"""**RESEARCH FINDINGS FROM WEB SEARCH**:

"""
    
    # Add search result summaries
    for idx, search_result in enumerate(search_results[:3], 1):
        prompt += f"**Research Source {idx}**: {search_result['query']}\n"
        for result in search_result.get("results", [])[:2]:
            prompt += f"- {result.get('title', 'No title')}\n"
            prompt += f"  Summary: {result.get('content', '')[:200]}...\n"
        prompt += "\n"
    
    prompt += f"""**POTENTIALLY RELEVANT METRICS** (extracted from research):
{', '.join(extracted_metrics[:15])}

**YOUR TASK**:

1. **Analyze the user's intent**: What specific aspects of performance does the user want to track or improve?

2. **Identify key metrics**: Based on the research findings and user request, what are the most important metrics to track?
   - Consider biomechanical measurements (angles, velocities, forces, positions)
   - Consider technique-specific requirements
   - Consider safety-critical metrics (e.g., landing impact, knee alignment)

3. **Prioritize metrics**: Rank metrics by:
   - Direct relevance to user's request
   - Importance for technique evaluation
   - Feasibility of measurement from video/pose data

4. **Provide reasoning**: Explain why each metric is important for this specific request.

**OUTPUT FORMAT**:

Provide a JSON response with this structure:
{{
  "key_metrics": [
    {{
      "metric_name": "metric name",
      "priority": "high|medium|low",
      "reasoning": "why this metric is important",
      "measurement_method": "how to measure from pose data"
    }}
  ],
  "recommended_analysis": [
    "analysis type 1",
    "analysis type 2"
  ],
  "summary": "brief summary of what metrics to track and why"
}}

**IMPORTANT**:
- Focus on metrics that can be measured from pose estimation data (keypoints, angles, velocities)
- Prioritize metrics directly related to the user's request
- Include safety-critical metrics (e.g., landing impact, joint alignment)
- Consider technique-specific requirements if technique is provided

Now analyze the user request and research findings to determine the optimal metrics to track.
"""
    
    return prompt


def main():
    """Main test function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test deep research for metric discovery")
    parser.add_argument(
        "--query",
        type=str,
        default="I want to track height and improve my landing technique",
        help="User query to test"
    )
    parser.add_argument(
        "--technique",
        type=str,
        default="bb_back_handspring",
        help="Technique name (optional)"
    )
    parser.add_argument(
        "--sport",
        type=str,
        default="gymnastics",
        help="Sport name"
    )
    
    args = parser.parse_args()
    
    # Run test
    result = test_deep_research_metric_discovery(
        user_query=args.query,
        technique=args.technique if args.technique else None,
        sport=args.sport
    )
    
    # Save results to file
    output_file = "deep_research_test_results.json"
    with open(output_file, "w") as f:
        # Remove search_results content for cleaner output
        clean_result = result.copy()
        for sr in clean_result.get("search_results", []):
            sr["results"] = [{"title": r.get("title"), "url": r.get("url")} for r in sr.get("results", [])]
        json.dump(clean_result, f, indent=2)
    
    print(f"\n💾 Results saved to: {output_file}")
    print("\n✅ Test complete!")


if __name__ == "__main__":
    main()





