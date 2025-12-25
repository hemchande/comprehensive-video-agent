#!/usr/bin/env python3
"""
Minimal test to verify frames and metrics are captured by the agent.
Tests the MetricsProcessor and workflow metric calculation pipeline.
"""

import sys
import os
import numpy as np
import cv2
import asyncio
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from cvMLAgent.ml_workflow import AgenticMLWorkflow
from cvMLAgent.model_selector import MLModelSelector
from cvMLAgent.technique_metrics import TechniqueSupervisedMetrics
from cvMLAgent.memory_integration import MemoryIndexIntegration
from cvMLAgent.metrics_processor import MetricsProcessor
from cvMLAgent.cv_tools import (
    FaceDetectionTool,
    WeightDetectionTool,
    PoseEstimationTool,
    PersonDetectionTool
)

import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_test_frame(width=640, height=480):
    """Create a test frame with a simple pattern"""
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    # Draw a simple pattern
    cv2.rectangle(frame, (100, 100), (540, 380), (0, 255, 0), 2)
    cv2.circle(frame, (320, 240), 50, (255, 0, 0), -1)
    return frame


async def test_metrics_capture():
    """Test that frames are processed and metrics are calculated"""
    logger.info("🧪 Starting metrics capture test...")
    
    # Initialize components
    logger.info("1. Initializing components...")
    
    # Create a mock LLM instance (not needed for this test)
    class MockLLM:
        pass
    
    mock_llm = MockLLM()
    
    # Initialize memory integration
    memory_integration = MemoryIndexIntegration(use_deep_research=False, llm_instance=mock_llm)
    logger.info("   ✅ Memory integration initialized")
    
    # Initialize CV tools
    cv_tools = {
        'face_detection': FaceDetectionTool(),
        'weight_detection': WeightDetectionTool(),
        'pose_estimation': PoseEstimationTool(),
        'person_detection': PersonDetectionTool()
    }
    logger.info(f"   ✅ Initialized {len(cv_tools)} CV tools")
    
    # Initialize technique metrics
    technique_metrics = TechniqueSupervisedMetrics(memory_integration)
    logger.info("   ✅ Technique metrics initialized")
    
    # Initialize model selector
    model_selector = MLModelSelector()
    logger.info("   ✅ Model selector initialized")
    
    # Initialize workflow
    workflow = AgenticMLWorkflow(
        model_selector=model_selector,
        cv_tools=cv_tools,
        technique_metrics=technique_metrics,
        memory_integration=memory_integration
    )
    logger.info("   ✅ Workflow initialized")
    
    # Set activity and technique
    workflow.current_activity = "gymnastics"
    workflow.current_technique = "bb_back_handspring"
    workflow.user_requests = ["height off floor", "knee straightness", "landing bend angles"]
    
    # Initialize workflow
    await workflow.initialize_workflow(
        technique="bb_back_handspring",
        user_requests=["height off floor", "knee straightness", "landing bend angles"]
    )
    logger.info("   ✅ Workflow initialized with technique and metrics")
    
    # Create MetricsProcessor
    logger.info("\n2. Creating MetricsProcessor...")
    metrics_processor = MetricsProcessor(workflow, cv_tools)
    logger.info("   ✅ MetricsProcessor created")
    
    # Test frame processing
    logger.info("\n3. Testing frame processing...")
    test_frames = []
    for i in range(5):
        frame = create_test_frame()
        test_frames.append(frame)
    
    logger.info(f"   Created {len(test_frames)} test frames")
    
    # Process frames through MetricsProcessor
    logger.info("\n4. Processing frames through MetricsProcessor...")
    processed_count = 0
    for i, frame in enumerate(test_frames):
        try:
            # Simulate what vision-agents framework does
            annotated_frame, pose_data = await metrics_processor.add_pose_to_ndarray(frame)
            processed_count += 1
            
            if i == 0:
                logger.info(f"   ✅ First frame processed")
                if pose_data:
                    logger.info(f"      Pose data keys: {list(pose_data.keys())[:5]}")
                else:
                    logger.warning(f"      ⚠️  No pose data returned (may be expected if no person in frame)")
            
        except Exception as e:
            logger.error(f"   ❌ Error processing frame {i}: {e}", exc_info=True)
    
    logger.info(f"   ✅ Processed {processed_count}/{len(test_frames)} frames")
    
    # Check if metrics were calculated
    logger.info("\n5. Checking if metrics were calculated...")
    metrics = workflow.workflow_state.get("metrics", {})
    
    if metrics:
        logger.info(f"   ✅ Metrics calculated: {len(metrics)} metrics")
        logger.info(f"   Sample metrics:")
        for i, (key, value) in enumerate(list(metrics.items())[:10]):
            logger.info(f"      - {key}: {value}")
    else:
        logger.warning(f"   ⚠️  No metrics found in workflow state")
        logger.warning(f"   This could mean:")
        logger.warning(f"      1. No pose keypoints were detected in test frames")
        logger.warning(f"      2. Metrics calculation failed")
        logger.warning(f"      3. Frames need actual person/pose data")
    
    # Check workflow state
    logger.info("\n6. Checking workflow state...")
    latest_frame = workflow.workflow_state.get("latest_frame")
    latest_keypoints = workflow.workflow_state.get("latest_pose_keypoints")
    
    if latest_frame is not None:
        logger.info(f"   ✅ Latest frame stored: shape {latest_frame.shape}")
    else:
        logger.warning(f"   ⚠️  No latest frame in workflow state")
    
    if latest_keypoints:
        logger.info(f"   ✅ Latest keypoints stored: {type(latest_keypoints)}")
    else:
        logger.warning(f"   ⚠️  No latest keypoints in workflow state")
    
    # Test with actual video frame (if available)
    logger.info("\n7. Testing with actual video frame (if available)...")
    test_video_path = Path("../Practice2/FX_1.5_Layout_1.mov")
    if not test_video_path.exists():
        test_video_path = Path("Practice2/FX_1.5_Layout_1.mov")
    if not test_video_path.exists():
        test_video_path = Path("../../Practice2/FX_1.5_Layout_1.mov")
    if test_video_path.exists():
        logger.info(f"   Found test video: {test_video_path}")
        try:
            cap = cv2.VideoCapture(str(test_video_path))
            ret, frame = cap.read()
            cap.release()
            
            if ret and frame is not None:
                logger.info(f"   ✅ Loaded frame from video: shape {frame.shape}")
                
                # Process the real frame
                annotated_frame, pose_data = await metrics_processor.add_pose_to_ndarray(frame)
                
                # Check metrics again
                metrics_after = workflow.workflow_state.get("metrics", {})
                if metrics_after:
                    logger.info(f"   ✅ Metrics after real frame: {len(metrics_after)} metrics")
                    logger.info(f"   Sample metrics:")
                    for i, (key, value) in enumerate(list(metrics_after.items())[:10]):
                        logger.info(f"      - {key}: {value:.2f}" if isinstance(value, (int, float)) else f"      - {key}: {value}")
                else:
                    logger.warning(f"   ⚠️  Still no metrics after real frame")
            else:
                logger.warning(f"   ⚠️  Could not read frame from video")
        except Exception as e:
            logger.error(f"   ❌ Error processing video frame: {e}", exc_info=True)
    else:
        logger.info(f"   ℹ️  Test video not found at {test_video_path}, skipping")
    
    # Final summary
    logger.info("\n" + "="*60)
    logger.info("📊 TEST SUMMARY")
    logger.info("="*60)
    
    final_metrics = workflow.workflow_state.get("metrics", {})
    if final_metrics:
        logger.info(f"✅ SUCCESS: Metrics are being calculated!")
        logger.info(f"   Total metrics: {len(final_metrics)}")
        logger.info(f"   Metrics will be saved to JSON when call ends")
    else:
        logger.warning(f"⚠️  WARNING: No metrics calculated")
        logger.warning(f"   This may be because:")
        logger.warning(f"   1. Test frames don't contain actual person/pose data")
        logger.warning(f"   2. Pose estimation needs real video frames with people")
        logger.warning(f"   3. MetricsProcessor is working but needs actual video stream")
    
    logger.info(f"\n✅ Test completed!")
    return len(final_metrics) > 0


if __name__ == "__main__":
    success = asyncio.run(test_metrics_capture())
    sys.exit(0 if success else 1)

