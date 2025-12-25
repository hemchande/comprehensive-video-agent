#!/usr/bin/env python3
"""
Complete Flow Test: User Request → Deep Research → Metric Discovery → Metric Calculation
Tests the entire pipeline without launching the streaming agent.
"""

import os
import sys
import json
import numpy as np
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from deep_search_reasoning import DeepSearchReasoning
from dynamic_metric_discovery import DynamicMetricDiscovery
from memory_integration import MemoryIndexIntegration
from technique_metrics import TechniqueSupervisedMetrics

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


def simulate_keypoints() -> Dict[str, Any]:
    """Simulate pose keypoints for testing"""
    return {
        'left_hip': [100, 200],
        'right_hip': [150, 200],
        'left_shoulder': [100, 100],
        'right_shoulder': [150, 100],
        'left_knee': [100, 300],
        'right_knee': [150, 300],
        'left_ankle': [100, 400],
        'right_ankle': [150, 400],
        'left_elbow': [80, 120],
        'right_elbow': [170, 120],
        'left_wrist': [70, 140],
        'right_wrist': [180, 140],
        'nose': [125, 80],
    }


def test_complete_flow(
    user_query: str,
    technique: Optional[str] = None,
    activity: Optional[str] = None
):
    """
    Test complete flow: User Request → Deep Research → Metric Discovery → Metric Calculation
    
    Args:
        user_query: User's request (e.g., "I want to analyze my gymnastics back handspring and track height")
        technique: Optional technique name (will be detected from query if not provided)
        activity: Optional activity domain (will be detected from query if not provided)
    """
    print_section("COMPLETE FLOW TEST")
    
    print(f"\n📝 User Query: \"{user_query}\"")
    
    # Step 0: Parse user request to detect activity and technique
    print_subsection("Step 0: Parsing User Request")
    
    from dynamic_metric_discovery import DynamicMetricDiscovery
    from memory_integration import MemoryIndexIntegration
    
    # Create temporary instance for parsing
    temp_memory = MemoryIndexIntegration()
    temp_discovery = DynamicMetricDiscovery(None, temp_memory)
    
    parsed = temp_discovery._parse_user_request(user_query)
    detected_activity = activity or parsed.get("activity") or temp_discovery._detect_activity_from_text(user_query, technique)
    detected_technique = technique or parsed.get("technique")
    
    print(f"   Parsed from user query:")
    print(f"      Activity: {detected_activity}")
    print(f"      Technique: {detected_technique}")
    print(f"      Track requests: {parsed.get('track', [])}")
    print(f"      Improve requests: {parsed.get('improve', [])}")
    
    print(f"\n🤸 Detected Technique: {detected_technique or 'Not specified'}")
    print(f"🏃 Detected Activity: {detected_activity}")
    
    # Step 1: Initialize Components
    print_subsection("Step 1: Initializing Components")
    
    try:
        deep_search = DeepSearchReasoning()
        print("✅ DeepSearchReasoning initialized")
        
        memory_integration = MemoryIndexIntegration(use_deep_research=True)
        print("✅ MemoryIndexIntegration initialized")
        
        metric_discovery = DynamicMetricDiscovery(deep_search, memory_integration)
        print("✅ DynamicMetricDiscovery initialized")
        
        technique_metrics = TechniqueSupervisedMetrics(memory_integration)
        print("✅ TechniqueSupervisedMetrics initialized")
        
    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        return
    
    # Step 2: Deep Research
    print_subsection("Step 2: Deep Research")
    
    research_findings = None
    try:
        print(f"🔍 Researching technique: {detected_technique or detected_activity}")
        print(f"   Activity: {detected_activity}")
        print(f"   User requests: {user_query}")
        
        research_findings = deep_search.research_technique(
            technique=detected_technique or detected_activity or "general",
            sport=detected_activity,
            user_requests=[user_query]
        )
        
        print(f"\n✅ Research complete!")
        print(f"   Research queries: {len(research_findings.get('research_queries', []))}")
        print(f"   Web search results: {len(research_findings.get('web_search_results', []))}")
        print(f"   Key metrics from research: {len(research_findings.get('key_metrics', []))}")
        
        if research_findings.get('research_queries'):
            print(f"\n   Research Queries:")
            for i, query in enumerate(research_findings['research_queries'][:3], 1):
                print(f"      {i}. {query}")
        
        if research_findings.get('web_search_results'):
            print(f"\n   Top Search Results:")
            for i, result in enumerate(research_findings['web_search_results'][:3], 1):
                title = result.get('title', 'No title')[:60]
                print(f"      {i}. {title}...")
        
        if research_findings.get('key_metrics'):
            print(f"\n   Key Metrics Discovered:")
            for metric in research_findings['key_metrics'][:10]:
                print(f"      - {metric}")
        
    except Exception as e:
        print(f"⚠️  Deep research failed: {e}")
        research_findings = {}
    
    # Step 3: Metric Discovery
    print_subsection("Step 3: Dynamic Metric Discovery")
    
    discovery_results = None
    try:
        print(f"🔍 Discovering metrics from user request...")
        
        discovery_results = metric_discovery.discover_metrics_from_request(
            user_text=user_query,
            technique=detected_technique,
            activity=detected_activity
        )
        
        discovered_metrics = discovery_results.get('metrics_to_track', [])
        from_research = discovery_results.get('discovered_from_research', False)
        
        print(f"\n✅ Metric discovery complete!")
        print(f"   Discovered {len(discovered_metrics)} metrics to track")
        print(f"   From deep research: {from_research}")
        
        print(f"\n   Metrics to Track:")
        for i, metric in enumerate(discovered_metrics, 1):
            print(f"      {i:2d}. {metric}")
        
        if discovery_results.get('improvement_focus'):
            print(f"\n   Improvement Focus:")
            for item in discovery_results['improvement_focus']:
                print(f"      - {item}")
        
    except Exception as e:
        print(f"❌ Metric discovery failed: {e}")
        return
    
    # Step 4: Metric Calculation
    print_subsection("Step 4: Metric Calculation")
    
    calculated_metrics = None
    try:
        print(f"📊 Calculating metrics for discovered list...")
        
        # Simulate keypoints
        keypoints = simulate_keypoints()
        previous_keypoints = simulate_keypoints()  # Same for testing
        
        # Calculate metrics
        calculated_metrics = technique_metrics.calculate_metrics(
            keypoints=keypoints,
            technique=detected_technique or "general",
            user_requests=discovered_metrics,
            frame_timestamp=0.033,  # 30fps
            previous_frame_keypoints=previous_keypoints
        )
        
        print(f"\n✅ Metric calculation complete!")
        print(f"   Calculated {len(calculated_metrics)} metrics total")
        
        # Group metrics by category
        categories = {
            'Height': [k for k in calculated_metrics.keys() if 'height' in k.lower()],
            'Hip': [k for k in calculated_metrics.keys() if 'hip' in k.lower()],
            'Shoulder': [k for k in calculated_metrics.keys() if 'shoulder' in k.lower()],
            'Knee': [k for k in calculated_metrics.keys() if 'knee' in k.lower()],
            'Extension': [k for k in calculated_metrics.keys() if 'extension' in k.lower()],
            'Angle': [k for k in calculated_metrics.keys() if 'angle' in k.lower()],
            'Velocity': [k for k in calculated_metrics.keys() if 'velocity' in k.lower()],
            'Force': [k for k in calculated_metrics.keys() if 'force' in k.lower()],
            'Flight': [k for k in calculated_metrics.keys() if 'flight' in k.lower()],
            'Landing': [k for k in calculated_metrics.keys() if 'landing' in k.lower()],
            'Impact': [k for k in calculated_metrics.keys() if 'impact' in k.lower()],
        }
        
        print(f"\n   Metric Categories:")
        for category, keys in categories.items():
            if keys:
                print(f"      {category}: {len(keys)} metrics")
                # Show sample values
                sample_key = keys[0]
                sample_value = calculated_metrics.get(sample_key, 0)
                print(f"         Example: {sample_key} = {sample_value:.2f}")
        
        # Show top metrics by value
        print(f"\n   Top Metrics (by absolute value):")
        sorted_metrics = sorted(
            calculated_metrics.items(),
            key=lambda x: abs(x[1]),
            reverse=True
        )
        for key, value in sorted_metrics[:10]:
            print(f"      {key}: {value:.2f}")
        
    except Exception as e:
        print(f"❌ Metric calculation failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Step 5: Summary
    print_section("FLOW SUMMARY")
    
    print(f"\n📝 User Query: \"{user_query}\"")
    print(f"🤸 Technique: {detected_technique or 'Not specified'}")
    print(f"🏃 Activity: {detected_activity}")
    
    print(f"\n🔍 Deep Research:")
    print(f"   Queries: {len(research_findings.get('research_queries', [])) if research_findings else 0}")
    print(f"   Results: {len(research_findings.get('web_search_results', [])) if research_findings else 0}")
    print(f"   Research Metrics: {len(research_findings.get('key_metrics', [])) if research_findings else 0}")
    
    print(f"\n📊 Metric Discovery:")
    print(f"   Discovered: {len(discovered_metrics)} metrics")
    print(f"   From Research: {from_research}")
    
    print(f"\n💻 Metric Calculation:")
    print(f"   Calculated: {len(calculated_metrics)} metrics")
    print(f"   Categories: {len([c for c in categories.values() if c])}")
    
    # Save results
    results = {
        "user_query": user_query,
        "detected_technique": detected_technique,
        "detected_activity": detected_activity,
        "parsed_request": parsed,
        "research_findings": {
            "queries": research_findings.get('research_queries', []) if research_findings else [],
            "results_count": len(research_findings.get('web_search_results', [])) if research_findings else 0,
            "key_metrics": research_findings.get('key_metrics', []) if research_findings else []
        },
        "discovery_results": {
            "metrics_to_track": discovered_metrics,
            "from_research": from_research,
            "improvement_focus": discovery_results.get('improvement_focus', [])
        },
        "calculated_metrics": {
            k: float(v) for k, v in calculated_metrics.items()
        },
        "metric_categories": {
            k: len(v) for k, v in categories.items() if v
        }
    }
    
    technique_name = (detected_technique or "general").replace('/', '_')
    output_file = f"flow_test_results_{technique_name}.json"
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\n💾 Results saved to: {output_file}")
    print("\n✅ Complete flow test finished!")
    
    return results


def main():
    """Main test function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test complete flow: Research → Discovery → Calculation")
    parser.add_argument(
        "--query",
        type=str,
        default="I want to track height and improve my landing technique",
        help="User query to test"
    )
    parser.add_argument(
        "--technique",
        type=str,
        default=None,
        help="Technique name (optional - will be detected from query)"
    )
    parser.add_argument(
        "--activity",
        type=str,
        default=None,
        choices=["gymnastics", "yoga", "fitness", "posture"],
        help="Activity domain (optional - will be detected from query)"
    )
    
    args = parser.parse_args()
    
    # Run test
    results = test_complete_flow(
        user_query=args.query,
        technique=args.technique,
        activity=args.activity
    )
    
    return results


if __name__ == "__main__":
    main()





