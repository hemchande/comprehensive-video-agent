#!/usr/bin/env python3
"""
Metrics Processor for CV ML Agent
Processes video frames to extract pose and calculate metrics for the workflow.
"""

import cv2
import numpy as np
from typing import Dict, Any, Optional, Tuple
import logging
import asyncio
from concurrent.futures import ThreadPoolExecutor
import time

logger = logging.getLogger(__name__)

# Try to import processor base classes if available
try:
    from vision_agents.core.processors.base_processor import VideoProcessor
    import aiortc
    from vision_agents.core.utils.video_forwarder import VideoForwarder
    PROCESSOR_AVAILABLE = True
except ImportError:
    PROCESSOR_AVAILABLE = False
    VideoProcessor = object
    VideoForwarder = None


class MetricsProcessor(VideoProcessor):
    """
    Processor that processes video frames to extract pose and calculate metrics.
    Integrates with the workflow to store metrics.
    """
    
    name = "metrics_processor"
    
    def __init__(self, workflow, cv_tools):
        """
        Initialize metrics processor.
        
        Args:
            workflow: AgenticMLWorkflow instance to store metrics
            cv_tools: Dictionary of CV tools (pose_estimation, etc.)
        """
        if PROCESSOR_AVAILABLE:
            super().__init__()
        
        self.workflow = workflow
        self.cv_tools = cv_tools
        self.frame_count = 0
        self.latest_frame = None
        self.latest_pose_data = None
        self.latest_keypoints = None
        self._video_forwarder: Optional[VideoForwarder] = None
        self._shutdown = False
        
        # Thread pool for CPU-intensive pose processing (prevents blocking event loop)
        self.executor = ThreadPoolExecutor(
            max_workers=2, thread_name_prefix="metrics_processor"
        )
        
        print("🔵 [MetricsProcessor] ✅ INITIALIZED")
        logger.info("✅ MetricsProcessor initialized")
        print(f"🔵 [MetricsProcessor] Workflow: {workflow is not None}, CV Tools: {len(cv_tools) if cv_tools else 0}")
        print(f"🔵 [MetricsProcessor] ThreadPoolExecutor created (max_workers=2) to prevent event loop blocking")
    
    def _process_pose_sync(self, frame_array: np.ndarray) -> Tuple[np.ndarray, Optional[Dict[str, Any]]]:
        """
        Synchronous method to process pose estimation.
        This runs in a thread pool executor to avoid blocking the event loop.
        
        Args:
            frame_array: Video frame as numpy array (BGR format)
        
        Returns:
            Tuple of (frame_array, pose_data)
        """
        try:
            # Extract pose using pose estimation tool
            pose_tool = self.cv_tools.get("pose_estimation") if self.cv_tools else None
            if not pose_tool:
                return frame_array, None
            
            # Use HRNet as primary method
            pose_result = pose_tool.estimate_pose(frame_array, method="hrnet")
            if "error" in pose_result:
                # Fallback to YOLO
                pose_result = pose_tool.estimate_pose(frame_array, method="yolo")
            
            return frame_array, pose_result if ("keypoints" in pose_result and pose_result["keypoints"]) else None
            
        except Exception as e:
            logger.error(f"❌ Error in _process_pose_sync: {e}", exc_info=True)
            return frame_array, None
    
    async def add_pose_to_ndarray(self, frame_array: np.ndarray, **kwargs) -> tuple:
        """
        Process frame array to extract pose and calculate metrics.
        This method is called by vision-agents framework for each frame.
        Uses thread pool executor to prevent blocking the event loop.
        
        Args:
            frame_array: Video frame as numpy array (BGR format)
            **kwargs: Additional arguments
        
        Returns:
            Tuple of (annotated_frame, pose_data)
        """
        # Exit early if processor is shutting down
        if self._shutdown:
            return frame_array, None
        
        try:
            self.frame_count += 1
            self.latest_frame = frame_array.copy()
            
            # Print every 30 frames to avoid spam
            if self.frame_count % 30 == 0:
                print(f"🔵 [MetricsProcessor] 📊 Processing frame #{self.frame_count} (shape: {frame_array.shape})")
            
            # Run pose estimation in thread pool to avoid blocking event loop
            loop = asyncio.get_event_loop()
            try:
                frame_array_copy, pose_result = await asyncio.wait_for(
                    loop.run_in_executor(self.executor, self._process_pose_sync, frame_array.copy()),
                    timeout=5.0  # 5 second timeout
                )
            except asyncio.TimeoutError:
                if self.frame_count % 30 == 0:
                    print(f"🔵 [MetricsProcessor] ⏰ Pose estimation timeout for frame #{self.frame_count}")
                logger.warning(f"⏰ Pose estimation timeout for frame {self.frame_count}")
                return frame_array, None
            
            if pose_result and "keypoints" in pose_result and pose_result["keypoints"]:
                self.latest_pose_data = pose_result
                self.latest_keypoints = pose_result["keypoints"]
                
                keypoint_count = len(pose_result["keypoints"]) if isinstance(pose_result["keypoints"], (list, dict)) else 0
                if self.frame_count == 1 or self.frame_count % 30 == 0:
                    print(f"🔵 [MetricsProcessor] ✅ Pose detected! Frame #{self.frame_count}, Keypoints: {keypoint_count}")
                
                # Store in workflow state for metric calculation
                if self.workflow:
                    timestamp = time.time()
                    self.workflow.workflow_state["latest_frame"] = frame_array
                    self.workflow.workflow_state["latest_pose_keypoints"] = pose_result["keypoints"]
                    self.workflow.workflow_state["latest_frame_timestamp"] = timestamp
                    
                    # Process frame for metrics (also in executor if it's blocking)
                    if hasattr(self.workflow, 'process_frame_for_metrics'):
                        if self.frame_count == 1 or self.frame_count % 30 == 0:
                            print(f"🔵 [MetricsProcessor] 🧮 Calculating metrics for frame #{self.frame_count}")
                        
                        # Run metric calculation in executor to avoid blocking
                        try:
                            await asyncio.wait_for(
                                loop.run_in_executor(
                                    self.executor,
                                    self.workflow.process_frame_for_metrics,
                                    frame_array,
                                    timestamp
                                ),
                                timeout=2.0  # 2 second timeout for metrics
                            )
                            
                            # Check if metrics were calculated
                            metrics = self.workflow.workflow_state.get("metrics", {})
                            if self.frame_count == 1 or self.frame_count % 30 == 0:
                                metric_count = len(metrics) if metrics else 0
                                print(f"🔵 [MetricsProcessor] 📈 Metrics calculated! Total metrics: {metric_count}")
                                if metric_count > 0:
                                    sample_keys = list(metrics.keys())[:5]
                                    print(f"🔵 [MetricsProcessor]    Sample metrics: {sample_keys}")
                        except asyncio.TimeoutError:
                            if self.frame_count % 30 == 0:
                                print(f"🔵 [MetricsProcessor] ⏰ Metrics calculation timeout for frame #{self.frame_count}")
                            logger.warning(f"⏰ Metrics calculation timeout for frame {self.frame_count}")
                    
                    if self.frame_count % 30 == 0:  # Log every 30 frames
                        logger.info(f"📊 Processed {self.frame_count} frames, calculated metrics")
            else:
                if self.frame_count == 1 or self.frame_count % 30 == 0:
                    print(f"🔵 [MetricsProcessor] ⚠️  No keypoints detected in frame #{self.frame_count}")
                logger.debug(f"⚠️  No keypoints detected in frame {self.frame_count}")
            
            # Return frame as-is (no overlay drawing, just processing)
            return frame_array, self.latest_pose_data
            
        except Exception as e:
            print(f"🔵 [MetricsProcessor] ❌ ERROR in add_pose_to_ndarray (frame #{self.frame_count}): {e}")
            logger.error(f"❌ Error in MetricsProcessor.add_pose_to_ndarray: {e}", exc_info=True)
            return frame_array, None
    
    async def add_pose_to_frame(self, frame, **kwargs):
        """
        Process VideoFrame object (if framework uses VideoFrame instead of ndarray).
        
        Args:
            frame: VideoFrame object
            **kwargs: Additional arguments
        
        Returns:
            Processed frame
        """
        try:
            if self.frame_count == 0 or (self.frame_count + 1) % 30 == 0:
                print(f"🔵 [MetricsProcessor] 🖼️  add_pose_to_frame() called (frame will be #{self.frame_count + 1})")
            
            # Convert VideoFrame to numpy array if needed
            if hasattr(frame, 'to_ndarray'):
                frame_array = frame.to_ndarray(format="bgr24")
            else:
                # Try to get array directly
                frame_array = np.array(frame) if hasattr(frame, '__array__') else None
            
            if frame_array is not None:
                # Process using add_pose_to_ndarray
                annotated_frame, pose_data = await self.add_pose_to_ndarray(frame_array, **kwargs)
                return annotated_frame
            else:
                if self.frame_count == 0 or (self.frame_count + 1) % 30 == 0:
                    print(f"🔵 [MetricsProcessor] ⚠️  Frame array is None in add_pose_to_frame")
                return frame
                
        except Exception as e:
            print(f"🔵 [MetricsProcessor] ❌ ERROR in add_pose_to_frame: {e}")
            logger.error(f"❌ Error in MetricsProcessor.add_pose_to_frame: {e}", exc_info=True)
            return frame
    
    async def process_video(
        self,
        track: "aiortc.VideoStreamTrack",
        participant_id: Optional[str] = None,
        shared_forwarder: Optional[VideoForwarder] = None,
    ) -> None:
        """
        Called by framework when video track is received.
        Sets up video processing and frame handlers.
        
        Args:
            track: Incoming video stream track
            participant_id: Optional participant ID
            shared_forwarder: Optional shared video forwarder
        """
        print("🔵 [MetricsProcessor] 🎬 process_video() CALLED by framework!")
        print(f"🔵 [MetricsProcessor]    Participant ID: {participant_id}")
        print(f"🔵 [MetricsProcessor]    Shared forwarder: {shared_forwarder is not None}")
        
        if not PROCESSOR_AVAILABLE:
            print("🔵 [MetricsProcessor] ⚠️  VideoProcessor not available - process_video may not work correctly")
            logger.warning("⚠️  VideoProcessor not available - process_video may not work correctly")
            return
        
        if self._video_forwarder is not None:
            print("🔵 [MetricsProcessor] 🎥 Stopping ongoing video processing for new track")
            logger.info("🎥 Stopping ongoing video processing for new track")
            await self._video_forwarder.remove_frame_handler(self._process_frame)
        
        print("🔵 [MetricsProcessor] 📹 Starting MetricsProcessor video processing")
        logger.info(f"📹 Starting MetricsProcessor video processing")
        self._video_forwarder = (
            shared_forwarder
            if shared_forwarder
            else VideoForwarder(
                track,
                max_buffer=30,  # 1 second at 30fps
                fps=30,
                name="metrics_forwarder",
            )
        )
        self._video_forwarder.add_frame_handler(
            self._process_frame, fps=30.0, name="metrics"
        )
        print("🔵 [MetricsProcessor] ✅ Video processing ACTIVE - frames will be processed!")
        logger.info("✅ MetricsProcessor video processing active")
    
    async def _process_frame(self, frame):
        """
        Internal frame handler called by VideoForwarder.
        Processes each frame to extract pose and calculate metrics.
        """
        try:
            # Print first frame and every 30th frame
            if self.frame_count == 0 or (self.frame_count + 1) % 30 == 0:
                print(f"🔵 [MetricsProcessor] 🎞️  _process_frame() called (frame will be #{self.frame_count + 1})")
            
            # Convert VideoFrame to numpy array
            if hasattr(frame, 'to_ndarray'):
                frame_array = frame.to_ndarray(format="bgr24")
            else:
                frame_array = np.array(frame)
            
            if frame_array is not None:
                # Process frame
                await self.add_pose_to_ndarray(frame_array)
            else:
                if self.frame_count == 0 or (self.frame_count + 1) % 30 == 0:
                    print(f"🔵 [MetricsProcessor] ⚠️  Frame array is None!")
        except Exception as e:
            print(f"🔵 [MetricsProcessor] ❌ ERROR in _process_frame: {e}")
            logger.error(f"❌ Error in _process_frame: {e}", exc_info=True)
    
    async def close(self) -> None:
        """Close the processor and clean up resources"""
        print(f"🔵 [MetricsProcessor] 🔚 close() called - Total frames processed: {self.frame_count}")
        
        # Mark as shutting down
        self._shutdown = True
        
        if self._video_forwarder:
            try:
                await self._video_forwarder.remove_frame_handler(self._process_frame)
            except Exception as e:
                logger.debug(f"Error removing frame handler: {e}")
        
        # Shutdown thread pool executor
        if hasattr(self, 'executor') and self.executor:
            print(f"🔵 [MetricsProcessor] 🔄 Shutting down ThreadPoolExecutor...")
            self.executor.shutdown(wait=True, timeout=5.0)
            print(f"🔵 [MetricsProcessor] ✅ ThreadPoolExecutor shut down")
        
        # Print final metrics summary
        if self.workflow:
            final_metrics = self.workflow.workflow_state.get("metrics", {})
            metric_count = len(final_metrics) if final_metrics else 0
            print(f"🔵 [MetricsProcessor] 📊 FINAL SUMMARY:")
            print(f"🔵 [MetricsProcessor]    Total frames processed: {self.frame_count}")
            print(f"🔵 [MetricsProcessor]    Total metrics calculated: {metric_count}")
            if metric_count > 0:
                print(f"🔵 [MetricsProcessor]    Metrics: {list(final_metrics.keys())[:10]}")
        
        logger.info("✅ MetricsProcessor closed")

