#!/usr/bin/env python3
"""
Test pose and face detection with a real image
"""

import cv2
import numpy as np
import logging
from pathlib import Path
import sys

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

from cv_tools import PoseEstimationTool, FaceDetectionTool, PersonDetectionTool

def test_with_image(image_path: str):
    """Test detection tools with a real image"""
    logger.info("=" * 60)
    logger.info(f"Testing with image: {image_path}")
    logger.info("=" * 60)
    
    # Load image
    image = cv2.imread(image_path)
    if image is None:
        logger.error(f"❌ Could not load image: {image_path}")
        return
    
    h, w = image.shape[:2]
    logger.info(f"✅ Image loaded: {w}x{h} pixels")
    
    # Test Pose Detection
    logger.info("\n" + "=" * 60)
    logger.info("POSE DETECTION TEST")
    logger.info("=" * 60)
    
    pose_tool = PoseEstimationTool()
    logger.info(f"HRNet model: {pose_tool.hrnet_model_path is not None}")
    logger.info(f"YOLO fallback: {pose_tool.yolo_model is not None}")
    
    # Try HRNet
    logger.info("\n🔍 Testing HRNet pose estimation...")
    result = pose_tool.estimate_pose(image, method="hrnet")
    if "error" not in result:
        keypoints = result.get('keypoints', {})
        logger.info(f"✅ HRNet pose detection successful!")
        logger.info(f"   Keypoints detected: {len(keypoints)}")
        logger.info(f"   Method: {result.get('method')}")
        logger.info(f"   Confidence: {result.get('confidence', 'N/A')}")
        
        if keypoints:
            logger.info("\n   Detected keypoints (first 10):")
            for i, (name, coords) in enumerate(list(keypoints.items())[:10]):
                if coords and len(coords) >= 2:
                    logger.info(f"      {name}: ({coords[0]:.1f}, {coords[1]:.1f})")
    else:
        logger.warning(f"⚠️  HRNet error: {result.get('error')}")
    
    # Try YOLO fallback
    logger.info("\n🔍 Testing YOLO pose estimation (fallback)...")
    result = pose_tool.estimate_pose(image, method="yolo")
    if "error" not in result:
        keypoints = result.get('keypoints', {})
        logger.info(f"✅ YOLO pose detection successful!")
        logger.info(f"   Keypoints detected: {len(keypoints)}")
        logger.info(f"   Method: {result.get('method')}")
        if keypoints:
            logger.info("\n   Detected keypoints (first 5):")
            for i, (name, coords) in enumerate(list(keypoints.items())[:5]):
                if coords and len(coords) >= 2:
                    logger.info(f"      {name}: ({coords[0]:.1f}, {coords[1]:.1f})")
    else:
        logger.warning(f"⚠️  YOLO error: {result.get('error')}")
    
    # Test Person Detection
    logger.info("\n" + "=" * 60)
    logger.info("PERSON DETECTION TEST")
    logger.info("=" * 60)
    
    person_tool = PersonDetectionTool()
    logger.info(f"PersonDetector model: {person_tool.person_detector_path is not None}")
    logger.info(f"YOLO fallback: {person_tool.yolo_model is not None}")
    
    logger.info("\n🔍 Testing HRNet PersonDetector...")
    detections = person_tool.detect_persons(image, method="hrnet")
    logger.info(f"✅ HRNet PersonDetector completed")
    logger.info(f"   Persons detected: {len(detections)}")
    for i, det in enumerate(detections):
        bbox = det.get('bbox', [])
        logger.info(f"   Person {i+1}: bbox={bbox}, confidence={det.get('confidence', 0):.2f}")
    
    logger.info("\n🔍 Testing YOLO person detection (fallback)...")
    detections = person_tool.detect_persons(image, method="yolo")
    logger.info(f"✅ YOLO person detection completed")
    logger.info(f"   Persons detected: {len(detections)}")
    for i, det in enumerate(detections):
        bbox = det.get('bbox', [])
        logger.info(f"   Person {i+1}: bbox={bbox}, confidence={det.get('confidence', 0):.2f}")
    
    # Test Face Detection
    logger.info("\n" + "=" * 60)
    logger.info("FACE DETECTION TEST")
    logger.info("=" * 60)
    
    face_tool = FaceDetectionTool()
    
    logger.info("\n🔍 Testing face detection...")
    faces = face_tool.detect_faces(image, method="opencv_dnn")
    logger.info(f"✅ Face detection completed")
    logger.info(f"   Faces detected: {len(faces)}")
    for i, face in enumerate(faces):
        bbox = face.get('bbox', [])
        logger.info(f"   Face {i+1}: bbox={bbox}, confidence={face.get('confidence', 0):.2f}")
    
    logger.info("\n" + "=" * 60)
    logger.info("✅ All detection tests completed!")
    logger.info("=" * 60)


if __name__ == "__main__":
    # Try to find a test image
    image_path = None
    
    # Check command line argument
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
    
    # Try to find an image in common locations
    if not image_path:
        test_paths = [
            "../practice1_labeled_output",
            "../Practice1",
            ".",
        ]
        for test_path in test_paths:
            test_dir = Path(test_path)
            if test_dir.exists():
                for ext in ["*.jpg", "*.jpeg", "*.png"]:
                    images = list(test_dir.glob(ext))
                    if images:
                        image_path = str(images[0])
                        break
                if image_path:
                    break
    
    if image_path and Path(image_path).exists():
        test_with_image(image_path)
    else:
        logger.error("❌ No image found. Usage: python test_detection_real.py [image_path]")
        logger.info("   Or place an image in: practice1_labeled_output/, Practice1/, or current directory")






