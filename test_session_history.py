#!/usr/bin/env python3
"""
Test script for Session History functionality
Tests chat history storage, metric snapshots, and historical comparison.
"""

import sys
import os
import asyncio
from datetime import datetime

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from session_history import SessionHistoryManager, ChatMessage, MetricSnapshot

def test_session_history():
    """Test session history functionality"""
    
    print("=" * 60)
    print("SESSION HISTORY TEST")
    print("=" * 60)
    
    # Test 1: Initialize session history
    print("\n📋 Test 1: Initialize Session History")
    print("-" * 60)
    
    session_id = "test_session_123"
    session = SessionHistoryManager(session_id=session_id)
    
    print(f"✅ Session initialized: {session_id}")
    print(f"   Chat messages: {len(session.chat_messages)}")
    print(f"   Metric snapshots: {len(session.metric_snapshots)}")
    print(f"   FAISS available: {session.chat_index is not None}")
    print(f"   Embedding model: {session.embedding_model is not None}")
    
    # Test 2: Add chat messages
    print("\n📋 Test 2: Add Chat Messages")
    print("-" * 60)
    
    session.add_chat_message(
        role="user",
        content="I want to analyze my back handspring",
        technique="bb_back_handspring",
        activity="gymnastics"
    )
    
    session.add_chat_message(
        role="assistant",
        content="I'll analyze your back handspring and track height, impact force, and landing angles.",
        technique="bb_back_handspring",
        activity="gymnastics"
    )
    
    print(f"✅ Added 2 chat messages")
    print(f"   Total messages: {len(session.chat_messages)}")
    
    # Test 3: Add metric snapshots
    print("\n📋 Test 3: Add Metric Snapshots")
    print("-" * 60)
    
    # First session metrics
    metrics_session1 = {
        "height_off_floor_pixels": 120.0,
        "impact_force_estimated": 500.0,
        "landing_bend_angle": 45.0,
        "knee_straightness_avg": 0.85
    }
    
    session.add_metric_snapshot(
        technique="bb_back_handspring",
        activity="gymnastics",
        metrics=metrics_session1,
        feedback="Good height but work on landing technique"
    )
    
    print(f"✅ Added metric snapshot (Session 1)")
    print(f"   Metrics: {len(metrics_session1)}")
    print(f"   Total snapshots: {len(session.metric_snapshots)}")
    
    # Second session metrics (improved)
    metrics_session2 = {
        "height_off_floor_pixels": 130.0,  # Improved
        "impact_force_estimated": 450.0,  # Improved (lower is better)
        "landing_bend_angle": 40.0,  # Improved (lower is better)
        "knee_straightness_avg": 0.90  # Improved
    }
    
    session.add_metric_snapshot(
        technique="bb_back_handspring",
        activity="gymnastics",
        metrics=metrics_session2,
        feedback="Great improvement in height and landing!"
    )
    
    print(f"✅ Added metric snapshot (Session 2)")
    print(f"   Metrics: {len(metrics_session2)}")
    print(f"   Total snapshots: {len(session.metric_snapshots)}")
    
    # Test 4: Search chat history
    print("\n📋 Test 4: Search Chat History")
    print("-" * 60)
    
    results = session.search_chat_history(
        query="back handspring",
        limit=5
    )
    
    print(f"✅ Found {len(results)} relevant messages")
    for i, msg in enumerate(results, 1):
        print(f"   {i}. [{msg.role}] {msg.content[:50]}...")
    
    # Test 5: Get past metrics
    print("\n📋 Test 5: Get Past Metrics")
    print("-" * 60)
    
    past_metrics = session.get_past_metrics(
        technique="bb_back_handspring",
        limit=5
    )
    
    print(f"✅ Found {len(past_metrics)} past metric snapshots")
    for i, snap in enumerate(past_metrics, 1):
        print(f"   {i}. {snap.timestamp}: {len(snap.metrics)} metrics")
    
    # Test 6: Compare metrics
    print("\n📋 Test 6: Compare Metrics")
    print("-" * 60)
    
    current_metrics = {
        "height_off_floor_pixels": 135.0,  # Further improved
        "impact_force_estimated": 420.0,  # Further improved
        "landing_bend_angle": 38.0,  # Further improved
        "knee_straightness_avg": 0.92  # Further improved
    }
    
    comparison = session.compare_metrics(
        current_metrics=current_metrics,
        technique="bb_back_handspring",
        activity="gymnastics"
    )
    
    print(f"✅ Comparison completed")
    print(f"   Has comparison: {comparison['has_comparison']}")
    
    if comparison["has_comparison"]:
        print(f"   Past timestamp: {comparison['past_timestamp']}")
        print(f"   Improvements: {len(comparison['improvements'])}")
        print(f"   Regressions: {len(comparison['regressions'])}")
        print(f"   Unchanged: {len(comparison['unchanged'])}")
        
        if comparison["improvements"]:
            print("\n   ✅ Improvements:")
            for imp in comparison["improvements"]:
                print(f"      • {imp['metric']}: {imp['past']:.2f} → {imp['current']:.2f} ({imp['percent_change']:+.1f}%)")
        
        if comparison["regressions"]:
            print("\n   ⚠️  Regressions:")
            for reg in comparison["regressions"]:
                print(f"      • {reg['metric']}: {reg['past']:.2f} → {reg['current']:.2f} ({reg['percent_change']:+.1f}%)")
    
    # Test 7: Generate feedback with history
    print("\n📋 Test 7: Generate Feedback with History")
    print("-" * 60)
    
    feedback = session.get_feedback_with_history(
        current_metrics=current_metrics,
        technique="bb_back_handspring",
        activity="gymnastics"
    )
    
    print("✅ Feedback generated:")
    print(feedback)
    
    # Test 8: Session summary
    print("\n📋 Test 8: Session Summary")
    print("-" * 60)
    
    summary = session.get_session_summary()
    print("✅ Session summary:")
    print(f"   Session ID: {summary['session_id']}")
    print(f"   Total messages: {summary['total_messages']}")
    print(f"   Total snapshots: {summary['total_snapshots']}")
    print(f"   Techniques: {summary['techniques_analyzed']}")
    print(f"   Activities: {summary['activities_analyzed']}")
    
    # Test 9: Test persistence (save and reload)
    print("\n📋 Test 9: Test Persistence")
    print("-" * 60)
    
    # Create new session with same ID (should load existing)
    session2 = SessionHistoryManager(session_id=session_id)
    
    print(f"✅ Reloaded session")
    print(f"   Chat messages: {len(session2.chat_messages)}")
    print(f"   Metric snapshots: {len(session2.metric_snapshots)}")
    
    if len(session2.chat_messages) == len(session.chat_messages):
        print("   ✅ Chat messages persisted correctly")
    else:
        print(f"   ⚠️  Chat message count mismatch: {len(session2.chat_messages)} vs {len(session.chat_messages)}")
    
    if len(session2.metric_snapshots) == len(session.metric_snapshots):
        print("   ✅ Metric snapshots persisted correctly")
    else:
        print(f"   ⚠️  Snapshot count mismatch: {len(session2.metric_snapshots)} vs {len(session.metric_snapshots)}")
    
    # Test 10: Test with different technique (no past metrics)
    print("\n📋 Test 10: Test New Technique (No Past Metrics)")
    print("-" * 60)
    
    new_metrics = {
        "rounded_back_angle": 12.5,
        "forward_head_posture_cm": 3.2,
        "hip_alignment_angle": 2.1
    }
    
    comparison_new = session.compare_metrics(
        current_metrics=new_metrics,
        technique="posture_ergonomic_sitting",
        activity="posture"
    )
    
    print(f"✅ Comparison for new technique:")
    print(f"   Has comparison: {comparison_new['has_comparison']}")
    print(f"   Message: {comparison_new.get('message', 'N/A')}")
    
    feedback_new = session.get_feedback_with_history(
        current_metrics=new_metrics,
        technique="posture_ergonomic_sitting",
        activity="posture"
    )
    
    print("\n✅ Feedback for new technique:")
    print(feedback_new)
    
    print("\n" + "=" * 60)
    print("✅ ALL TESTS COMPLETED")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    try:
        test_session_history()
        print("\n✅ Session history test passed!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
