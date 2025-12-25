#!/usr/bin/env python3
"""
Test face detection only on back handspring video
"""

import logging
import sys
import cv2
import numpy as np
from pathlib import Path
from typing import Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import face recognition tool
from face_recognition_tool import FaceRecognitionTool

def find_video() -> Optional[Path]:
    """Find the back handspring video"""
    candidates = [
        Path("../Practice1/BB_Back_Handspring_1.mov"),
        Path("Practice1/BB_Back_Handspring_1.mov"),
        Path("/Users/eishahemchand/meshTest/Practice1/BB_Back_Handspring_1.mov"),
        Path("BB_Back_Handspring_1.mov"),
    ]
    
    for candidate in candidates:
        if candidate.exists():
            logger.info(f"✅ Found video: {candidate}")
            return candidate
    
    logger.error("❌ Could not find video: Practice1/BB_Back_Handspring_1.mov")
    logger.error("   Searched paths:")
    for candidate in candidates:
        logger.error(f"     - {candidate}")
    return None


def test_face_detection_only(video_path: Path):
    """Test face detection only on video"""
    logger.info("=" * 60)
    logger.info("FACE DETECTION TEST (ONLY)")
    logger.info("=" * 60)
    
    # Initialize face recognition tool
    logger.info("\n🔧 Initializing face recognition tool...")
    
    try:
        face_tool = FaceRecognitionTool()
        logger.info("✅ Face recognition tool initialized")
    except Exception as e:
        logger.error(f"❌ Failed to initialize face recognition tool: {e}")
        return False
    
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
    output_video_path = output_dir / f"{video_path.stem}_face_detection_only.mp4"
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
    face_count = 0
    total_faces_detected = 0
    
    logger.info("\n🔄 Processing frames with face detection...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        if frame_count % 30 == 0:  # Log every second
            logger.info(f"   Processing frame {frame_count}/{total_frames} ({frame_count/total_frames*100:.1f}%)")
        
        # Create overlay frame
        overlay_frame = frame.copy()
        
        # Face detection and recognition
        try:
            face_detections = face_tool.detect_and_identify(frame)
            if face_detections:
                face_count += 1
                total_faces_detected += len(face_detections)
                
                # Draw face recognition overlay
                overlay_frame = face_tool.draw_face_overlay(
                    overlay_frame,
                    face_detections
                )
                
                identified = sum(1 for f in face_detections if f.get("identified", False))
                if frame_count % 30 == 0:
                    logger.info(f"   ✅ Frame {frame_count}: {len(face_detections)} faces ({identified} identified)")
        except Exception as e:
            logger.warning(f"⚠️  Face detection error on frame {frame_count}: {e}")
        
        # Write overlay frame
        video_writer.write(overlay_frame)
    
    cap.release()
    video_writer.release()
    
    logger.info("\n" + "=" * 60)
    logger.info("PROCESSING SUMMARY")
    logger.info("=" * 60)
    logger.info(f"✅ Processed {frame_count} frames")
    logger.info(f"   Frames with faces: {face_count}")
    logger.info(f"   Total faces detected: {total_faces_detected}")
    logger.info(f"   Average faces per frame: {total_faces_detected/frame_count:.2f}" if frame_count > 0 else "   Average faces per frame: 0.00")
    logger.info(f"\n✅ Overlay video saved to: {output_video_path}")
    
    return True


def main():
    """Main test function"""
    logger.info("\n" + "=" * 60)
    logger.info("FACE DETECTION TEST (ONLY)")
    logger.info("=" * 60)
    
    # Find video
    video_path = find_video()
    if not video_path:
        logger.error("❌ Could not find video")
        return False
    
    # Run test
    success = test_face_detection_only(video_path)
    
    if success:
        logger.info("\n✅ Test completed successfully!")
        logger.info("   Check test_output/ for the overlay video")
    else:
        logger.error("\n❌ Test failed")
    
    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)



