#!/usr/bin/env python3
"""
Test pose and face detection with a real image
Creates a simple test image with a person-like shape for testing
"""

import cv2
import numpy as np
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from cv_tools import PoseEstimationTool, FaceDetectionTool, PersonDetectionTool

def create_test_person_image():
    """Create a simple test image with a person-like shape"""
    image = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Draw a simple stick figure
    # Head
    cv2.circle(image, (320, 80), 30, (255, 255, 255), -1)
    
    # Body (torso)
    cv2.line(image, (320, 110), (320, 250), (255, 255, 255), 5)
    
    # Arms
    cv2.line(image, (320, 150), (250, 200), (255, 255, 255), 5)  # Left arm
    cv2.line(image, (320, 150), (390, 200), (255, 255, 255), 5)  # Right arm
    
    # Legs
    cv2.line(image, (320, 250), (280, 350), (255, 255, 255), 5)  # Left leg
    cv2.line(image, (320, 250), (360, 350), (255, 255, 255), 5)  # Right leg
    
    return image

def main():
    logger.info("🧪 Testing Pose and Face Detection with Test Image")
    logger.info("=" * 60)
    
    # Create test image
    logger.info("Creating test image with person-like shape...")
    test_image = create_test_person_image()
    
    # Save test image
    test_image_path = "test_person_image.jpg"
    cv2.imwrite(test_image_path, test_image)
    logger.info(f"✅ Saved test image: {test_image_path}")
    
    # Initialize tools
    logger.info("\n" + "=" * 60)
    logger.info("Initializing Detection Tools")
    logger.info("=" * 60)
    
    pose_tool = PoseEstimationTool()
    face_tool = FaceDetectionTool()
    person_tool = PersonDetectionTool()
    
    logger.info(f"✅ PoseEstimationTool initialized")
    logger.info(f"   HRNet: {pose_tool.hrnet_model_path is not None}")
    logger.info(f"   YOLO: {pose_tool.yolo_model is not None}")
    
    logger.info(f"✅ FaceDetectionTool initialized")
    logger.info(f"   OpenCV DNN: {face_tool.opencv_dnn_net is not None}")
    
    logger.info(f"✅ PersonDetectionTool initialized")
    logger.info(f"   HRNet PersonDetector: {person_tool.person_detector_path is not None}")
    logger.info(f"   YOLO: {person_tool.yolo_model is not None}")
    
    # Test Pose Detection
    logger.info("\n" + "=" * 60)
    logger.info("Testing Pose Detection")
    logger.info("=" * 60)
    
    # Test HRNet
    logger.info("\n🔍 Testing HRNet pose detection...")
    try:
        hrnet_result = pose_tool.estimate_pose(test_image, method="hrnet")
        if "error" in hrnet_result:
            logger.warning(f"⚠️  HRNet: {hrnet_result['error']}")
        else:
            keypoints = hrnet_result.get("keypoints", {})
            valid_keypoints = {k: v for k, v in keypoints.items() if v and v[0] > 0 and v[1] > 0}
            logger.info(f"✅ HRNet detected {len(valid_keypoints)} valid keypoints (out of {len(keypoints)} total)")
            if valid_keypoints:
                logger.info("   Detected keypoints:")
                for name, coords in list(valid_keypoints.items())[:10]:
                    logger.info(f"     {name}: ({coords[0]:.1f}, {coords[1]:.1f})")
    except Exception as e:
        logger.error(f"❌ HRNet test failed: {e}", exc_info=True)
    
    # Test YOLO
    logger.info("\n🔍 Testing YOLO pose detection...")
    try:
        yolo_result = pose_tool.estimate_pose(test_image, method="yolo")
        if "error" in yolo_result:
            logger.warning(f"⚠️  YOLO: {yolo_result['error']}")
        else:
            keypoints = yolo_result.get("keypoints", {})
            valid_keypoints = {k: v for k, v in keypoints.items() if v and v[0] > 0 and v[1] > 0}
            logger.info(f"✅ YOLO detected {len(valid_keypoints)} valid keypoints (out of {len(keypoints)} total)")
            if valid_keypoints:
                logger.info("   Detected keypoints:")
                for name, coords in list(valid_keypoints.items())[:10]:
                    logger.info(f"     {name}: ({coords[0]:.1f}, {coords[1]:.1f})")
    except Exception as e:
        logger.error(f"❌ YOLO test failed: {e}", exc_info=True)
    
    # Test Face Detection
    logger.info("\n" + "=" * 60)
    logger.info("Testing Face Detection")
    logger.info("=" * 60)
    
    logger.info("\n🔍 Testing face detection...")
    try:
        faces = face_tool.detect_faces(test_image, method="opencv_dnn")
        logger.info(f"✅ Detected {len(faces)} face(s)")
        if faces:
            for i, face in enumerate(faces):
                bbox = face.get("bbox", [])
                conf = face.get("confidence", 0.0)
                logger.info(f"   Face {i+1}: bbox={bbox}, confidence={conf:.2f}")
        else:
            logger.info("   (No faces detected in test image - expected for stick figure)")
    except Exception as e:
        logger.error(f"❌ Face detection test failed: {e}", exc_info=True)
    
    # Test Person Detection
    logger.info("\n" + "=" * 60)
    logger.info("Testing Person Detection")
    logger.info("=" * 60)
    
    # Test HRNet PersonDetector
    logger.info("\n🔍 Testing HRNet PersonDetector...")
    try:
        hrnet_persons = person_tool.detect_persons(test_image, method="hrnet")
        logger.info(f"✅ HRNet PersonDetector detected {len(hrnet_persons)} person(s)")
        if hrnet_persons:
            for i, person in enumerate(hrnet_persons):
                bbox = person.get("bbox", [])
                conf = person.get("confidence", 0.0)
                logger.info(f"   Person {i+1}: bbox={bbox}, confidence={conf:.2f}")
        else:
            logger.info("   (No persons detected - may need real person image)")
    except Exception as e:
        logger.error(f"❌ HRNet PersonDetector test failed: {e}", exc_info=True)
    
    # Test YOLO person detection
    logger.info("\n🔍 Testing YOLO person detection...")
    try:
        yolo_persons = person_tool.detect_persons(test_image, method="yolo")
        logger.info(f"✅ YOLO detected {len(yolo_persons)} person(s)")
        if yolo_persons:
            for i, person in enumerate(yolo_persons):
                bbox = person.get("bbox", [])
                conf = person.get("confidence", 0.0)
                logger.info(f"   Person {i+1}: bbox={bbox}, confidence={conf:.2f}")
        else:
            logger.info("   (No persons detected - may need real person image)")
    except Exception as e:
        logger.error(f"❌ YOLO person detection test failed: {e}", exc_info=True)
    
    logger.info("\n" + "=" * 60)
    logger.info("✅ All detection tests completed!")
    logger.info("=" * 60)
    logger.info(f"\nTest image saved: {test_image_path}")
    logger.info("To test with a real image, run:")
    logger.info("  python test_detection.py /path/to/your/image.jpg")

if __name__ == "__main__":
    main()






