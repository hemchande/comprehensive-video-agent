#!/usr/bin/env python3
"""
Isolated test for HRNet working within the agent
Tests pose estimation using HRNet in the agent context
"""

import logging
import sys
import cv2
import numpy as np
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import agent components
from cv_tools import PoseEstimationTool, PersonDetectionTool
from technique_metrics import TechniqueSupervisedMetrics
from memory_integration import MemoryIndexIntegration
from model_selector import MLModelSelector, ModelType, ModelVariant

def test_hrnet_initialization():
    """Test HRNet initialization"""
    logger.info("=" * 60)
    logger.info("TEST 1: HRNet Initialization")
    logger.info("=" * 60)
    
    try:
        pose_tool = PoseEstimationTool()
        
        # Check if HRNet is available
        if hasattr(pose_tool, 'hrnet_model_path') and pose_tool.hrnet_model_path:
            logger.info(f"✅ HRNet model path: {pose_tool.hrnet_model_path}")
            logger.info(f"   Model exists: {pose_tool.hrnet_model_path.exists()}")
        else:
            logger.warning("⚠️  HRNet model path not found")
        
        # Check if HRNet model is loaded
        if hasattr(pose_tool, 'hrnet_model'):
            if pose_tool.hrnet_model is not None:
                logger.info("✅ HRNet model is loaded")
            else:
                logger.info("ℹ️  HRNet model will be loaded on first use (lazy loading)")
        
        # Check YOLO fallback
        if hasattr(pose_tool, 'yolo_model') and pose_tool.yolo_model:
            logger.info("✅ YOLO fallback available")
        
        return pose_tool
        
    except Exception as e:
        logger.error(f"❌ Error initializing PoseEstimationTool: {e}", exc_info=True)
        return None


def test_hrnet_pose_estimation(pose_tool, test_image_path=None):
    """Test HRNet pose estimation on an image"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 2: HRNet Pose Estimation")
    logger.info("=" * 60)
    
    if not pose_tool:
        logger.error("❌ PoseEstimationTool not available")
        return None
    
    # Create a test image if no path provided
    if test_image_path and Path(test_image_path).exists():
        image = cv2.imread(str(test_image_path))
        logger.info(f"📸 Loaded test image: {test_image_path}")
    else:
        # Create a simple test image (640x480, person-like shape)
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        image.fill(255)  # White background
        
        # Draw a simple stick figure
        cv2.circle(image, (320, 100), 20, (0, 0, 0), -1)  # Head
        cv2.line(image, (320, 120), (320, 200), (0, 0, 0), 3)  # Torso
        cv2.line(image, (320, 150), (280, 180), (0, 0, 0), 3)  # Left arm
        cv2.line(image, (320, 150), (360, 180), (0, 0, 0), 3)  # Right arm
        cv2.line(image, (320, 200), (300, 300), (0, 0, 0), 3)  # Left leg
        cv2.line(image, (320, 200), (340, 300), (0, 0, 0), 3)  # Right leg
        
        logger.info("📸 Created synthetic test image")
    
    if image is None:
        logger.error("❌ Could not create/load test image")
        return None
    
    logger.info(f"   Image shape: {image.shape}")
    
    # Test HRNet pose estimation
    try:
        logger.info("\n🔍 Testing HRNet pose estimation...")
        result = pose_tool.estimate_pose(image, method="hrnet")
        
        if "error" in result:
            logger.warning(f"⚠️  HRNet error: {result['error']}")
            
            # Try fallback to YOLO
            logger.info("\n🔄 Trying YOLO fallback...")
            result = pose_tool.estimate_pose(image, method="yolo")
            if "error" in result:
                logger.error(f"❌ YOLO also failed: {result['error']}")
                return None
            else:
                logger.warning("⚠️  Using YOLO (HRNet not available)")
        else:
            logger.info("✅ HRNet pose estimation successful!")
        
        # Check method used
        method = result.get("method", "unknown")
        logger.info(f"   Method used: {method}")
        
        if method == "hrnet":
            logger.info("✅ HRNet is working correctly!")
        elif method == "yolo":
            logger.warning("⚠️  YOLO was used instead of HRNet")
        
        # Check keypoints
        keypoints = result.get("keypoints", {})
        if keypoints:
            logger.info(f"✅ Detected {len(keypoints)} keypoints")
            logger.info(f"   Keypoints: {list(keypoints.keys())[:5]}...")
            
            # Show some keypoint values
            for i, (name, coords) in enumerate(list(keypoints.items())[:3]):
                if isinstance(coords, (list, tuple)) and len(coords) >= 2:
                    logger.info(f"   {name}: ({coords[0]:.1f}, {coords[1]:.1f})")
        else:
            logger.warning("⚠️  No keypoints detected")
        
        return result
        
    except Exception as e:
        logger.error(f"❌ Error in pose estimation: {e}", exc_info=True)
        return None


def test_model_selector_hrnet():
    """Test that model selector prefers HRNet"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 3: Model Selector HRNet Preference")
    logger.info("=" * 60)
    
    try:
        selector = MLModelSelector()
        
        # Test pose estimation selection
        user_requests = ["height off floor", "knee straightness"]
        selected_models, reasoning = selector.select_models(
            user_requests=user_requests,
            technique="bb_back_handspring"
        )
        
        # Check if HRNet was selected
        if ModelType.POSE_ESTIMATION in selected_models:
            variant = selected_models[ModelType.POSE_ESTIMATION]
            logger.info(f"✅ Selected model variant: {variant.value}")
            
            if variant == ModelVariant.HRNET:
                logger.info("✅ HRNet was correctly selected!")
            else:
                logger.warning(f"⚠️  {variant.value} was selected instead of HRNet")
        else:
            logger.warning("⚠️  No pose estimation model selected")
        
        return selected_models
        
    except Exception as e:
        logger.error(f"❌ Error in model selector: {e}", exc_info=True)
        return None


def test_workflow_hrnet_integration():
    """Test workflow integration with HRNet"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 4: Workflow HRNet Integration")
    logger.info("=" * 60)
    
    try:
        from ml_workflow import AgenticMLWorkflow
        
        # Initialize components
        memory = MemoryIndexIntegration()
        technique_metrics = TechniqueSupervisedMetrics(memory)
        model_selector = MLModelSelector()
        
        cv_tools = {
            'pose_estimation': PoseEstimationTool(),
            'person_detection': PersonDetectionTool()
        }
        
        workflow = AgenticMLWorkflow(
            model_selector=model_selector,
            cv_tools=cv_tools,
            technique_metrics=technique_metrics,
            memory_integration=memory
        )
        
        logger.info("✅ Workflow initialized")
        
        # Initialize workflow
        import asyncio
        async def test_init():
            await workflow.initialize_workflow(
                technique="bb_back_handspring",
                user_requests=["height off floor", "knee straightness"]
            )
            
            # Check selected models
            if workflow.selected_models:
                for model_type, variant in workflow.selected_models.items():
                    logger.info(f"   {model_type.value}: {variant.value}")
                    if model_type == ModelType.POSE_ESTIMATION:
                        if variant == ModelVariant.HRNET:
                            logger.info("✅ HRNet selected in workflow!")
                        else:
                            logger.warning(f"⚠️  {variant.value} selected instead of HRNet")
            
            # Check workflow sequence
            if workflow.workflow_sequence:
                pose_step = next(
                    (s for s in workflow.workflow_sequence if s.get("model_type") == "pose_estimation"),
                    None
                )
                if pose_step:
                    variant = pose_step.get("model_variant", "unknown")
                    logger.info(f"   Pose step variant: {variant}")
                    if variant == "hrnet":
                        logger.info("✅ Workflow sequence uses HRNet!")
        
        asyncio.run(test_init())
        
        return workflow
        
    except Exception as e:
        logger.error(f"❌ Error in workflow integration: {e}", exc_info=True)
        return None


def main():
    """Run all HRNet tests"""
    logger.info("\n" + "=" * 60)
    logger.info("HRNET AGENT ISOLATION TEST")
    logger.info("=" * 60)
    logger.info("")
    
    results = {
        "initialization": False,
        "pose_estimation": False,
        "model_selector": False,
        "workflow_integration": False
    }
    
    # Test 1: Initialization
    pose_tool = test_hrnet_initialization()
    if pose_tool:
        results["initialization"] = True
    
    # Test 2: Pose Estimation
    if pose_tool:
        result = test_hrnet_pose_estimation(pose_tool)
        if result and result.get("method") == "hrnet":
            results["pose_estimation"] = True
        elif result and result.get("method") == "yolo":
            logger.warning("⚠️  HRNet not available - YOLO used as fallback")
    
    # Test 3: Model Selector
    selected_models = test_model_selector_hrnet()
    if selected_models and ModelType.POSE_ESTIMATION in selected_models:
        if selected_models[ModelType.POSE_ESTIMATION] == ModelVariant.HRNET:
            results["model_selector"] = True
    
    # Test 4: Workflow Integration
    workflow = test_workflow_hrnet_integration()
    if workflow:
        results["workflow_integration"] = True
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("TEST SUMMARY")
    logger.info("=" * 60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        logger.info(f"{status}: {test_name}")
    
    all_passed = all(results.values())
    
    if all_passed:
        logger.info("\n✅ All tests passed! HRNet is working correctly in the agent.")
    else:
        logger.warning("\n⚠️  Some tests failed. Check the logs above for details.")
        if not results["pose_estimation"]:
            logger.warning("   - HRNet pose estimation may not be available")
            logger.warning("   - Check HRNET_REPO_PATH and model files")
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)




