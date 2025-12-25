#!/usr/bin/env python3
"""
Test script for pose detection and face detection
Tests HRNet pose estimation and face detection tools
"""

import cv2
import numpy as np
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from cv_tools import PoseEstimationTool, FaceDetectionTool, PersonDetectionTool

def test_pose_detection(image_path: str = None):
    """Test pose detection with a test image or webcam"""
    logger.info("=" * 60)
    logger.info("Testing Pose Detection")
    logger.info("=" * 60)
    
    pose_tool = PoseEstimationTool()
    
    # Check available methods
    logger.info(f"HRNet available: {pose_tool.hrnet_model_path is not None}")
    if pose_tool.hrnet_model_path:
        logger.info(f"  HRNet model: {pose_tool.hrnet_model_path}")
    logger.info(f"YOLO available: {pose_tool.yolo_model is not None}")
    
    # Try to get a test image
    if image_path and Path(image_path).exists():
        logger.info(f"Loading test image: {image_path}")
        image = cv2.imread(image_path)
    else:
        # Try to capture from webcam
        logger.info("Attempting to capture from webcam...")
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            logger.warning("⚠️  Could not open webcam. Creating a test image instead.")
            # Create a simple test image
            image = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(image, "Test Image - No Webcam", (50, 240), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        else:
            ret, image = cap.read()
            cap.release()
            if not ret:
                logger.warning("⚠️  Could not capture from webcam. Using test image.")
                image = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.putText(image, "Test Image", (50, 240), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    
    if image is None:
        logger.error("❌ Could not get image for testing")
        return
    
    logger.info(f"Image shape: {image.shape}")
    
    # Test HRNet pose detection
    logger.info("\n🔍 Testing HRNet pose detection...")
    try:
        hrnet_result = pose_tool.estimate_pose(image, method="hrnet")
        if "error" in hrnet_result:
            logger.warning(f"⚠️  HRNet error: {hrnet_result['error']}")
        else:
            keypoints = hrnet_result.get("keypoints", {})
            logger.info(f"✅ HRNet detected {len(keypoints)} keypoints")
            if keypoints:
                logger.info("   Sample keypoints:")
                for i, (name, coords) in enumerate(list(keypoints.items())[:5]):
                    logger.info(f"     {name}: ({coords[0]:.1f}, {coords[1]:.1f})")
    except Exception as e:
        logger.error(f"❌ HRNet test failed: {e}", exc_info=True)
    
    # Test YOLO pose detection (fallback)
    logger.info("\n🔍 Testing YOLO pose detection (fallback)...")
    try:
        yolo_result = pose_tool.estimate_pose(image, method="yolo")
        if "error" in yolo_result:
            logger.warning(f"⚠️  YOLO error: {yolo_result['error']}")
        else:
            keypoints = yolo_result.get("keypoints", {})
            logger.info(f"✅ YOLO detected {len(keypoints)} keypoints")
            if keypoints:
                logger.info("   Sample keypoints:")
                for i, (name, coords) in enumerate(list(keypoints.items())[:5]):
                    logger.info(f"     {name}: ({coords[0]:.1f}, {coords[1]:.1f})")
    except Exception as e:
        logger.error(f"❌ YOLO test failed: {e}", exc_info=True)
    
    logger.info("\n" + "=" * 60)


def test_face_detection(image_path: str = None):
    """Test face detection"""
    logger.info("=" * 60)
    logger.info("Testing Face Detection")
    logger.info("=" * 60)
    
    face_tool = FaceDetectionTool()
    
    logger.info(f"OpenCV DNN available: {face_tool.opencv_dnn_net is not None}")
    
    # Try to get a test image
    if image_path and Path(image_path).exists():
        logger.info(f"Loading test image: {image_path}")
        image = cv2.imread(image_path)
    else:
        # Try to capture from webcam
        logger.info("Attempting to capture from webcam...")
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            logger.warning("⚠️  Could not open webcam. Creating a test image instead.")
            image = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(image, "Test Image - No Webcam", (50, 240), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        else:
            ret, image = cap.read()
            cap.release()
            if not ret:
                logger.warning("⚠️  Could not capture from webcam. Using test image.")
                image = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.putText(image, "Test Image", (50, 240), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    
    if image is None:
        logger.error("❌ Could not get image for testing")
        return
    
    logger.info(f"Image shape: {image.shape}")
    
    # Test face detection
    logger.info("\n🔍 Testing face detection...")
    try:
        faces = face_tool.detect_faces(image, method="opencv_dnn")
        logger.info(f"✅ Detected {len(faces)} face(s)")
        for i, face in enumerate(faces):
            bbox = face.get("bbox", [])
            conf = face.get("confidence", 0.0)
            logger.info(f"   Face {i+1}: bbox={bbox}, confidence={conf:.2f}")
    except Exception as e:
        logger.error(f"❌ Face detection test failed: {e}", exc_info=True)
    
    logger.info("\n" + "=" * 60)


def test_person_detection(image_path: str = None):
    """Test person detection"""
    logger.info("=" * 60)
    logger.info("Testing Person Detection")
    logger.info("=" * 60)
    
    person_tool = PersonDetectionTool()
    
    logger.info(f"HRNet PersonDetector available: {person_tool.person_detector_path is not None}")
    if person_tool.person_detector_path:
        logger.info(f"  PersonDetector model: {person_tool.person_detector_path}")
    logger.info(f"YOLO person detector available: {person_tool.yolo_model is not None}")
    
    # Try to get a test image
    if image_path and Path(image_path).exists():
        logger.info(f"Loading test image: {image_path}")
        image = cv2.imread(image_path)
    else:
        # Try to capture from webcam
        logger.info("Attempting to capture from webcam...")
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            logger.warning("⚠️  Could not open webcam. Creating a test image instead.")
            image = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(image, "Test Image - No Webcam", (50, 240), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        else:
            ret, image = cap.read()
            cap.release()
            if not ret:
                logger.warning("⚠️  Could not capture from webcam. Using test image.")
                image = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.putText(image, "Test Image", (50, 240), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    
    if image is None:
        logger.error("❌ Could not get image for testing")
        return
    
    logger.info(f"Image shape: {image.shape}")
    
    # Test HRNet PersonDetector
    logger.info("\n🔍 Testing HRNet PersonDetector...")
    try:
        hrnet_persons = person_tool.detect_persons(image, method="hrnet")
        logger.info(f"✅ HRNet PersonDetector detected {len(hrnet_persons)} person(s)")
        for i, person in enumerate(hrnet_persons):
            bbox = person.get("bbox", [])
            conf = person.get("confidence", 0.0)
            logger.info(f"   Person {i+1}: bbox={bbox}, confidence={conf:.2f}")
    except Exception as e:
        logger.error(f"❌ HRNet PersonDetector test failed: {e}", exc_info=True)
    
    # Test YOLO person detection (fallback)
    logger.info("\n🔍 Testing YOLO person detection (fallback)...")
    try:
        yolo_persons = person_tool.detect_persons(image, method="yolo")
        logger.info(f"✅ YOLO detected {len(yolo_persons)} person(s)")
        for i, person in enumerate(yolo_persons):
            bbox = person.get("bbox", [])
            conf = person.get("confidence", 0.0)
            logger.info(f"   Person {i+1}: bbox={bbox}, confidence={conf:.2f}")
    except Exception as e:
        logger.error(f"❌ YOLO person detection test failed: {e}", exc_info=True)
    
    logger.info("\n" + "=" * 60)


if __name__ == "__main__":
    import sys
    
    # Optional: provide image path as argument
    image_path = sys.argv[1] if len(sys.argv) > 1 else None
    
    logger.info("🧪 Testing CV Detection Tools")
    logger.info("")
    
    # Test pose detection
    test_pose_detection(image_path)
    
    # Test face detection
    test_face_detection(image_path)
    
    # Test person detection
    test_person_detection(image_path)
    
    logger.info("")
    logger.info("✅ All tests completed!")
    logger.info("")
    logger.info("Note: If webcam is not available, tests use a blank test image.")
    logger.info("      Provide an image path as argument for better testing:")
    logger.info("      python test_detection.py /path/to/image.jpg")






