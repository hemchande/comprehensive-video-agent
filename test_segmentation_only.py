#!/usr/bin/env python3
"""
Test segmentation overlay using Roboflow model on video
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

# Import segmentation tool
from segmentation_tool import SegmentationTool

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


def test_segmentation_only(video_path: Path):
    """Test segmentation overlay only on video"""
    logger.info("=" * 60)
    logger.info("SEGMENTATION OVERLAY TEST (ROBOFLOW)")
    logger.info("=" * 60)
    
    # Initialize segmentation tool
    logger.info("\n🔧 Initializing Roboflow segmentation tool...")
    
    try:
        segmentation_tool = SegmentationTool()
        logger.info("✅ Segmentation tool initialized")
        
        # Check if available
        if not segmentation_tool.is_available():
            logger.warning("⚠️  Segmentation tool may not be fully available")
    except Exception as e:
        logger.error(f"❌ Failed to initialize segmentation tool: {e}")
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
    output_video_path = output_dir / f"{video_path.stem}_segmentation_overlay.mp4"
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
    total_segments = 0
    
    logger.info("\n🔄 Processing frames with Roboflow segmentation...")
    logger.info("   (Processing every 10th frame for speed - change to 1 for all frames)")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # Process every 10th frame for speed (change to 1 for all frames)
        if frame_count % 10 != 0:
            # Still write frame to video (without processing)
            video_writer.write(frame)
            continue
        
        if frame_count % 30 == 0:  # Log every second
            logger.info(f"   Processing frame {frame_count}/{total_frames} ({frame_count/total_frames*100:.1f}%)")
        
        # Create overlay frame
        overlay_frame = frame.copy()
        
        # Segmentation using Roboflow
        try:
            seg_result = segmentation_tool.segment_frame(frame)
            
            # Log details periodically
            if frame_count % 30 == 0:
                count = seg_result.get('count', 0)
                segments = seg_result.get('segments', [])
                logger.info(f"   Segmentation result: {count} segments (list has {len(segments)} items)")
                if seg_result.get("error"):
                    logger.warning(f"   ⚠️  Error: {seg_result.get('error')}")
                # Debug: check raw result structure on first frame
                if frame_count == 10:
                    raw_result = seg_result.get("raw_result", {})
                    logger.info(f"\n   🔍 DEBUGGING RAW RESULT (frame {frame_count}):")
                    logger.info(f"   Type: {type(raw_result)}")
                    
                    if isinstance(raw_result, dict):
                        logger.info(f"   Keys: {list(raw_result.keys())}")
                        # Print full structure
                        import json
                        try:
                            result_str = json.dumps(raw_result, indent=2, default=str)
                            logger.info(f"   Full structure (first 1000 chars):\n{result_str[:1000]}")
                        except:
                            logger.info(f"   Structure (repr, first 1000 chars): {repr(raw_result)[:1000]}")
                    else:
                        logger.info(f"   Value (first 1000 chars): {str(raw_result)[:1000]}")
            
            # Get segments (check both 'segments' and 'count')
            segments = seg_result.get("segments", [])
            
            # If segments list is empty but count > 0, or vice versa, log it
            if segments and len(segments) > 0:
                segmentation_count += 1
                total_segments += len(segments)
                
                # Draw segmentation overlay
                overlay_frame = segmentation_tool.draw_segmentation_overlay(
                    overlay_frame,
                    segments
                )
                
                if frame_count % 30 == 0:
                    logger.info(f"   ✅ Frame {frame_count}: {len(segments)} segments drawn")
                    # Show segment classes
                    classes = [s.get("class", "unknown") for s in segments]
                    logger.info(f"      Classes: {set(classes)}")
            elif seg_result.get("count", 0) > 0:
                # Count says there are segments but list is empty - parsing issue
                logger.warning(f"   ⚠️  Frame {frame_count}: count={seg_result.get('count')} but segments list is empty")
        except Exception as e:
            logger.warning(f"⚠️  Segmentation error on frame {frame_count}: {e}")
            import traceback
            logger.debug(traceback.format_exc())
        
        # Write overlay frame
        video_writer.write(overlay_frame)
    
    cap.release()
    video_writer.release()
    
    logger.info("\n" + "=" * 60)
    logger.info("PROCESSING SUMMARY")
    logger.info("=" * 60)
    logger.info(f"✅ Processed {frame_count} frames")
    logger.info(f"   Frames with segments: {segmentation_count}")
    logger.info(f"   Total segments detected: {total_segments}")
    logger.info(f"   Average segments per frame: {total_segments/frame_count:.2f}" if frame_count > 0 else "   Average segments per frame: 0.00")
    logger.info(f"\n✅ Overlay video saved to: {output_video_path}")
    
    if segmentation_count == 0:
        logger.warning("\n⚠️  No segments detected in any frames.")
        logger.warning("   Possible reasons:")
        logger.warning("   1. Roboflow API may not be detecting segments in this video")
        logger.warning("   2. Video content may not match the segmentation model")
        logger.warning("   3. Check Roboflow API key and workflow configuration")
        logger.warning("   4. Check raw_result structure in logs above")
    
    return True


def main():
    """Main test function"""
    logger.info("\n" + "=" * 60)
    logger.info("SEGMENTATION OVERLAY TEST (ROBOFLOW)")
    logger.info("=" * 60)
    
    # Find video
    video_path = find_video()
    if not video_path:
        logger.error("❌ Could not find video")
        return False
    
    # Run test
    success = test_segmentation_only(video_path)
    
    if success:
        logger.info("\n✅ Test completed successfully!")
        logger.info("   Check test_output/ for the overlay video")
    else:
        logger.error("\n❌ Test failed")
    
    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)



