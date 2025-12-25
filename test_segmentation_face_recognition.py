#!/usr/bin/env python3
"""
Test segmentation and facial recognition on back handspring video
"""

import logging
import sys
import cv2
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import tools
from segmentation_tool import SegmentationTool
from face_recognition_tool import FaceRecognitionTool
from cv_tools import PoseEstimationTool

def find_back_handspring_video() -> Optional[Path]:
    """Find the back handspring video"""
    candidates = [
        Path("../Practice1/BB_Back_Handspring_1_overlay.mp4"),
        Path("Practice1/BB_Back_Handspring_1_overlay.mp4"),
        Path("/Users/eishahemchand/meshTest/Practice1/BB_Back_Handspring_1_overlay.mp4"),
        Path("BB_Back_Handspring_1_overlay.mp4"),
        Path("../hrnet-metrics-server/test_output/back_handspring_metrics_overlay.mp4"),
        Path("hrnet-metrics-server/test_output/back_handspring_metrics_overlay.mp4"),
    ]
    
    for candidate in candidates:
        if candidate.exists():
            logger.info(f"✅ Found video: {candidate}")
            return candidate
    
    logger.error("❌ Could not find back handspring video")
    logger.error("   Searched paths:")
    for candidate in candidates:
        logger.error(f"     - {candidate}")
    return None


def test_segmentation_and_face_recognition(video_path: Path):
    """Test segmentation and facial recognition on video"""
    logger.info("=" * 60)
    logger.info("SEGMENTATION & FACIAL RECOGNITION TEST")
    logger.info("=" * 60)
    
    # Initialize tools
    logger.info("\n🔧 Initializing tools...")
    
    try:
        segmentation_tool = SegmentationTool()
        logger.info("✅ Segmentation tool initialized")
    except Exception as e:
        logger.error(f"❌ Failed to initialize segmentation tool: {e}")
        return False
    
    try:
        face_recognition_tool = FaceRecognitionTool()
        logger.info("✅ Face recognition tool initialized")
    except Exception as e:
        logger.error(f"❌ Failed to initialize face recognition tool: {e}")
        return False
    
    try:
        pose_tool = PoseEstimationTool()
        logger.info("✅ Pose estimation tool initialized (for overlay)")
    except Exception as e:
        logger.warning(f"⚠️  Pose tool initialization warning: {e}")
        pose_tool = None
    
    # Open video
    logger.info(f"\n📹 Opening video: {video_path}")
    cap = cv2.VideoCapture(str(video_path))
    
    if not cap.isOpened():
        logger.error(f"❌ Could not open video: {video_path}")
        return False
    
    # Get video properties
    fps = int(cap.get(cv2.CAP_PROP_FPS)) or 30
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    logger.info(f"   FPS: {fps}")
    logger.info(f"   Resolution: {width}x{height}")
    logger.info(f"   Total frames: {total_frames}")
    
    # Create output directory
    output_dir = Path("test_output")
    output_dir.mkdir(exist_ok=True)
    
    # Setup video writer for overlay
    output_video_path = output_dir / f"{video_path.stem}_segmentation_face_overlay.mp4"
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    video_writer = cv2.VideoWriter(
        str(output_video_path),
        fourcc,
        fps,
        (width, height)
    )
    
    logger.info(f"📹 Will save overlay video to: {output_video_path}")
    
    # Process frames
    frame_count = 0
    segmentation_count = 0
    face_count = 0
    pose_count = 0
    
    logger.info("\n🔄 Processing frames...")
    logger.info("   (Processing every 5th frame for speed)")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # Process every 5th frame for speed (or every frame for full analysis)
        if frame_count % 5 != 0:
            # Still write frame to video (without processing)
            video_writer.write(frame)
            continue
        
        if frame_count % 30 == 0:  # Log every second
            logger.info(f"   Processing frame {frame_count}/{total_frames} ({frame_count/total_frames*100:.1f}%)")
        
        # Create overlay frame
        overlay_frame = frame.copy()
        
        # 1. Pose estimation (for skeleton overlay)
        pose_keypoints = None
        if pose_tool:
            try:
                pose_result = pose_tool.estimate_pose(frame, method="hrnet")
                if "keypoints" in pose_result and pose_result["keypoints"]:
                    pose_keypoints = pose_result["keypoints"]
                    pose_count += 1
                    
                    # Draw pose skeleton
                    overlay_frame = draw_pose_skeleton(overlay_frame, pose_keypoints)
            except Exception as e:
                logger.debug(f"Pose estimation error on frame {frame_count}: {e}")
        
        # 2. Segmentation
        try:
            seg_result = segmentation_tool.segment_frame(frame)
            
            # Log segmentation result details
            if frame_count % 30 == 0:  # Log every second
                count = seg_result.get('count', 0)
                segments = seg_result.get('segments', [])
                logger.info(f"   Segmentation result: {count} segments")
                if seg_result.get("error"):
                    logger.warning(f"   Segmentation error: {seg_result.get('error')}")
                elif count == 0 and segments:
                    logger.info(f"   ⚠️  Count is 0 but segments list has {len(segments)} items")
                # Check raw result structure
                if frame_count == 5:  # Log once for debugging
                    raw_result = seg_result.get("raw_result", {})
                    logger.info(f"   Raw result keys: {list(raw_result.keys()) if isinstance(raw_result, dict) else 'Not a dict'}")
            
            segments = seg_result.get("segments", [])
            if segments and len(segments) > 0:
                segmentation_count += 1
                
                # Draw segmentation overlay
                overlay_frame = segmentation_tool.draw_segmentation_overlay(
                    overlay_frame,
                    segments
                )
                
                if frame_count % 30 == 0:
                    logger.info(f"   ✅ Frame {frame_count}: {len(segments)} segments detected")
        except Exception as e:
            logger.warning(f"⚠️  Segmentation error on frame {frame_count}: {e}")
        
        # 3. Face recognition
        try:
            face_detections = face_recognition_tool.detect_and_identify(frame)
            if face_detections:
                face_count += 1
                
                # Draw face recognition overlay
                overlay_frame = face_recognition_tool.draw_face_overlay(
                    overlay_frame,
                    face_detections
                )
                
                identified = sum(1 for f in face_detections if f.get("identified", False))
                if frame_count % 30 == 0:
                    logger.info(f"   ✅ Frame {frame_count}: {len(face_detections)} faces ({identified} identified)")
        except Exception as e:
            logger.warning(f"⚠️  Face recognition error on frame {frame_count}: {e}")
        
        # Write overlay frame
        video_writer.write(overlay_frame)
    
    cap.release()
    video_writer.release()
    
    logger.info("\n" + "=" * 60)
    logger.info("PROCESSING SUMMARY")
    logger.info("=" * 60)
    logger.info(f"✅ Processed {frame_count} frames")
    logger.info(f"   Segmentation: {segmentation_count} frames with segments")
    logger.info(f"   Face recognition: {face_count} frames with faces")
    logger.info(f"   Pose detection: {pose_count} frames with pose")
    logger.info(f"\n✅ Overlay video saved to: {output_video_path}")
    
    return True


def draw_pose_skeleton(frame: np.ndarray, keypoints: Dict[str, List[float]]) -> np.ndarray:
    """Draw pose skeleton on frame"""
    overlay = frame.copy()
    
    # Define skeleton connections (COCO format)
    skeleton_connections = [
        # Head
        ("nose", "left_eye"),
        ("nose", "right_eye"),
        ("left_eye", "left_ear"),
        ("right_eye", "right_ear"),
        # Torso
        ("left_shoulder", "right_shoulder"),
        ("left_shoulder", "left_hip"),
        ("right_shoulder", "right_hip"),
        ("left_hip", "right_hip"),
        # Left arm
        ("left_shoulder", "left_elbow"),
        ("left_elbow", "left_wrist"),
        # Right arm
        ("right_shoulder", "right_elbow"),
        ("right_elbow", "right_wrist"),
        # Left leg
        ("left_hip", "left_knee"),
        ("left_knee", "left_ankle"),
        # Right leg
        ("right_hip", "right_knee"),
        ("right_knee", "right_ankle"),
    ]
    
    # Draw connections
    for start_key, end_key in skeleton_connections:
        start_point = keypoints.get(start_key)
        end_point = keypoints.get(end_key)
        
        if start_point and end_point and len(start_point) >= 2 and len(end_point) >= 2:
            # Check if points are valid (not NaN)
            if not (np.isnan(start_point[0]) or np.isnan(start_point[1]) or
                   np.isnan(end_point[0]) or np.isnan(end_point[1])):
                start = (int(start_point[0]), int(start_point[1]))
                end = (int(end_point[0]), int(end_point[1]))
                cv2.line(overlay, start, end, (0, 255, 0), 2)  # Green lines
    
    # Draw keypoints
    for keypoint_name, coords in keypoints.items():
        if coords and len(coords) >= 2:
            if not (np.isnan(coords[0]) or np.isnan(coords[1])):
                x, y = int(coords[0]), int(coords[1])
                cv2.circle(overlay, (x, y), 5, (0, 255, 0), -1)  # Green circles
    
    return overlay


def main():
    """Main test function"""
    logger.info("\n" + "=" * 60)
    logger.info("SEGMENTATION & FACIAL RECOGNITION TEST")
    logger.info("=" * 60)
    
    # Find video
    video_path = find_back_handspring_video()
    if not video_path:
        logger.error("❌ Could not find back handspring video")
        logger.error("   Please provide video path as argument or ensure video exists")
        return False
    
    # Run test
    success = test_segmentation_and_face_recognition(video_path)
    
    if success:
        logger.info("\n✅ Test completed successfully!")
        logger.info("   Check test_output/ for the overlay video")
    else:
        logger.error("\n❌ Test failed")
    
    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)



