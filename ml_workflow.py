#!/usr/bin/env python3
"""
Agentic ML Workflow
Orchestrates the ML workflow with reasoning on sequence of steps.
"""

import logging
import asyncio
import json
import cv2
import numpy as np
import time
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class AgenticMLWorkflow:
    """
    Agentic ML workflow that:
    1. Reasons about sequence of steps
    2. Selects appropriate models
    3. Executes workflow steps
    4. Chains model outputs
    5. Provides comprehensive analysis
    """
    
    def __init__(
        self,
        model_selector,
        cv_tools: Dict[str, Any],
        technique_metrics,
        memory_integration
    ):
        self.model_selector = model_selector
        self.cv_tools = cv_tools
        self.technique_metrics = technique_metrics
        self.memory_integration = memory_integration
        self.session_history = None  # Will be set by main.py
        
        self.current_technique: Optional[str] = None
        self.current_activity: Optional[str] = None
        self.user_requests: List[str] = []
        self.selected_models: Dict = {}
        self.workflow_sequence: List[Dict[str, Any]] = []
        self.workflow_state: Dict[str, Any] = {}
        self.pending_tasks: List[Dict[str, Any]] = []
        self.completed_steps: List[Dict[str, Any]] = []
        self.call_id: Optional[str] = None
        self.transcript: List[Dict[str, Any]] = []  # List of {role, content, timestamp}
    
    async def initialize_workflow(
        self,
        technique: str,
        user_requests: List[str],
        research_findings: Optional[Dict[str, Any]] = None,
        activity: Optional[str] = None
    ):
        """
        Initialize workflow with technique and user requests.
        Can be called multiple times to update metrics dynamically.
        
        Args:
            technique: Technique name
            user_requests: List of requested metrics/analyses
            research_findings: Optional deep research findings to inform model selection
        """
        self.current_technique = technique
        self.current_activity = activity
        self.user_requests = user_requests
        
        # Reset rotation state for new sequence
        if self.technique_metrics and hasattr(self.technique_metrics, 'reset_rotation_state'):
            self.technique_metrics.reset_rotation_state()
            logger.debug("🔄 Reset rotation tracking state for new sequence")
        
        logger.info(f"🔧 Initializing workflow for technique: {technique}")
        logger.info(f"   User requests: {', '.join(user_requests)}")
        
        # Step 1: Select models with reasoning (can use research findings)
        selected_models, reasoning = self.model_selector.select_models(
            user_requests=user_requests,
            technique=technique,
            research_findings=research_findings
        )
        
        self.selected_models = selected_models
        self.workflow_sequence = reasoning.workflow_sequence
        
        logger.info(f"✅ Selected {len(selected_models)} models")
        logger.info(f"✅ Workflow sequence: {len(self.workflow_sequence)} steps")
        
        # Log reasoning
        reasoning_summary = self.model_selector.get_reasoning_summary()
        logger.info(f"\n{reasoning_summary}")
        
        # Initialize workflow state
        self.workflow_state = {
            "technique": technique,
            "user_requests": user_requests,
            "selected_models": {k.value: v.value for k, v in selected_models.items()},
            "workflow_sequence": self.workflow_sequence,
            "reasoning": reasoning.to_dict(),
            "start_time": datetime.utcnow().isoformat(),
            "current_step": 0,
            "frame_data": {},
            "frames": [],  # Store frames with overlays for video output
            "metrics": {},
            "analysis": {},
            "transcript": self.transcript  # Store transcript in workflow state
        }
        
        # Create pending tasks from workflow sequence
        self.pending_tasks = [
            {
                "step": step["step"],
                "task": step,
                "status": "pending"
            }
            for step in self.workflow_sequence
        ]
    
    def has_pending_tasks(self) -> bool:
        """Check if there are pending tasks"""
        return len([t for t in self.pending_tasks if t["status"] == "pending"]) > 0
    
    async def execute_next_step(self, agent=None):
        """
        Execute the next step in the workflow.
        
        Args:
            agent: Optional agent instance for LLM communication
        """
        # Find next pending task
        next_task = None
        for task in self.pending_tasks:
            if task["status"] == "pending":
                # Check if dependencies are met
                step_info = task["task"]
                depends_on = step_info.get("depends_on", [])
                
                if not depends_on or all(
                    any(completed["step"] == dep for completed in self.completed_steps)
                    for dep in depends_on
                ):
                    next_task = task
                    break
        
        if not next_task:
            return
        
        step_info = next_task["task"]
        step_number = step_info["step"]
        model_type = step_info.get("model_type")
        
        logger.info(f"🔄 Executing step {step_number}: {step_info.get('purpose')}")
        
        try:
            # Execute based on step type
            if model_type == "person_detection":
                result = await self._execute_person_detection(step_info)
            elif model_type == "face_detection":
                result = await self._execute_face_detection(step_info)
            elif model_type == "pose_estimation":
                result = await self._execute_pose_estimation(step_info)
            elif model_type == "weight_estimation":
                result = await self._execute_weight_estimation(step_info)
            elif model_type == "metric_extraction":
                result = await self._execute_metric_extraction(step_info)
            elif model_type == "fig_standards_comparison":
                result = await self._execute_standards_comparison(step_info)
            else:
                result = {"status": "skipped", "reason": f"Unknown step type: {model_type}"}
            
            # Mark task as completed
            next_task["status"] = "completed"
            self.completed_steps.append({
                "step": step_number,
                "result": result,
                "timestamp": datetime.utcnow().isoformat()
            })
            
            # Store result in workflow state
            self.workflow_state["frame_data"][f"step_{step_number}"] = result
            
            logger.info(f"✅ Step {step_number} completed")
            
            # If agent available, send update
            if agent and hasattr(agent, 'llm'):
                await self._send_step_update(agent, step_number, result)
                
        except Exception as e:
            logger.error(f"❌ Error executing step {step_number}: {e}", exc_info=True)
            next_task["status"] = "failed"
            next_task["error"] = str(e)
    
    async def _execute_person_detection(self, step_info: Dict[str, Any]) -> Dict[str, Any]:
        """Execute person detection step"""
        # This would process current frame
        # For now, return placeholder
        return {
            "status": "completed",
            "detections": [],
            "note": "Person detection would process current frame"
        }
    
    async def _execute_face_detection(self, step_info: Dict[str, Any]) -> Dict[str, Any]:
        """Execute face detection step"""
        face_tool = self.cv_tools.get("face_detection")
        if face_tool:
            # Would process current frame
            return {
                "status": "completed",
                "faces": [],
                "note": "Face detection would process current frame"
            }
        return {"status": "skipped", "reason": "Face detection tool not available"}
    
    async def _execute_pose_estimation(self, step_info: Dict[str, Any]) -> Dict[str, Any]:
        """Execute pose estimation step using HRNet (preferred)"""
        pose_tool = self.cv_tools.get("pose_estimation")
        if pose_tool:
            # Use HRNet as primary method (more accurate for detailed analysis)
            model_variant = step_info.get("model_variant", "hrnet")
            
            # Try to get latest frame from workflow state if available
            latest_frame = self.workflow_state.get("latest_frame")
            if latest_frame is not None:
                try:
                    # Process frame with pose estimation
                    pose_result = pose_tool.estimate_pose(latest_frame, method="hrnet")
                    if "error" in pose_result:
                        # Fallback to YOLO
                        pose_result = pose_tool.estimate_pose(latest_frame, method="yolo")
                    
                    if "keypoints" in pose_result and pose_result["keypoints"]:
                        # Store keypoints for metric extraction
                        self.workflow_state["latest_pose_keypoints"] = pose_result["keypoints"]
                        return {
                            "status": "completed",
                            "keypoints": pose_result["keypoints"],
                            "model_variant": model_variant,
                            "method": "hrnet" if "error" not in pose_result else "yolo"
                        }
                except Exception as e:
                    logger.error(f"Error in pose estimation: {e}", exc_info=True)
            
            # If no frame available, return placeholder
            return {
                "status": "completed",
                "keypoints": {},
                "model_variant": model_variant,
                "method": "hrnet",
                "note": "Pose estimation ready (waiting for frame)"
            }
        return {"status": "skipped", "reason": "Pose estimation tool not available"}
    
    async def _execute_weight_estimation(self, step_info: Dict[str, Any]) -> Dict[str, Any]:
        """Execute weight estimation step"""
        weight_tool = self.cv_tools.get("weight_detection")
        if weight_tool:
            # Would use pose keypoints from previous step
            return {
                "status": "completed",
                "weight_estimate": {},
                "note": "Weight estimation would use pose keypoints"
            }
        return {"status": "skipped", "reason": "Weight detection tool not available"}
    
    async def _execute_metric_extraction(self, step_info: Dict[str, Any]) -> Dict[str, Any]:
        """Execute metric extraction step"""
        # Get keypoints from pose estimation step or latest pose keypoints
        pose_result = None
        keypoints = None
        
        # First try to get from latest pose keypoints (from frame processing)
        if "latest_pose_keypoints" in self.workflow_state:
            keypoints = self.workflow_state["latest_pose_keypoints"]
            pose_result = {"keypoints": keypoints}
        else:
            # Fallback to completed steps
            for completed in self.completed_steps:
                if completed["step"] == 3:  # Pose estimation step
                    pose_result = completed.get("result", {})
                    break
        
        if pose_result and pose_result.get("keypoints"):
            keypoints = pose_result["keypoints"]
        elif keypoints is None:
            # Try to get from workflow state directly
            keypoints = self.workflow_state.get("latest_pose_keypoints")
        
        if keypoints:
            # Use discovered metrics if available, otherwise use user_requests
            metrics_to_calculate = self.user_requests
            if not metrics_to_calculate:
                # Default to base metrics based on activity
                if self.current_activity == "gymnastics":
                    metrics_to_calculate = [
                        "height off floor",
                        "impact force",
                        "landing bend angles",
                        "knee straightness"
                    ]
                elif self.current_activity == "posture":
                    metrics_to_calculate = [
                        "rounded back",
                        "arched back",
                        "hunched shoulders",
                        "forward head posture",
                        "hyperextended knees",
                        "bowed knees",
                        "hip alignment"
                    ]
                else:
                    metrics_to_calculate = [
                        "height off floor",
                        "impact force",
                        "landing bend angles",
                        "knee straightness"
                    ]
            
            # Get previous keypoints for velocity/acceleration calculations
            previous_keypoints = self.workflow_state.get("previous_pose_keypoints")
            frame_timestamp = self.workflow_state.get("latest_frame_timestamp")
            
            metrics = self.technique_metrics.calculate_metrics(
                keypoints=keypoints,
                technique=self.current_technique or "unknown",
                user_requests=metrics_to_calculate,
                frame_timestamp=frame_timestamp,
                previous_frame_keypoints=previous_keypoints
            )
            
            # Merge with existing metrics (accumulate across frames)
            existing_metrics = self.workflow_state.get("metrics", {})
            if existing_metrics:
                # For metrics that should be accumulated (like rotations), keep max/sum
                # For others, use latest value
                for key, value in metrics.items():
                    if "rotation" in key.lower() or "total" in key.lower():
                        # Keep maximum or sum for rotation metrics
                        if key in existing_metrics:
                            existing_metrics[key] = max(existing_metrics[key], value) if "peak" in key.lower() else value
                        else:
                            existing_metrics[key] = value
                    else:
                        # Use latest value
                        existing_metrics[key] = value
                self.workflow_state["metrics"] = existing_metrics
            else:
                self.workflow_state["metrics"] = metrics
            
            # Store previous keypoints for next calculation
            self.workflow_state["previous_pose_keypoints"] = keypoints.copy() if keypoints else None
            
            # Store metrics in session history for comparison
            if self.session_history and self.current_technique:
                self.session_history.add_metric_snapshot(
                    technique=self.current_technique,
                    activity=self.current_activity or "unknown",
                    metrics=self.workflow_state["metrics"]
                )
            
            return {
                "status": "completed",
                "metrics": self.workflow_state["metrics"],
                "metric_count": len(self.workflow_state["metrics"]),
                "metrics_tracked": metrics_to_calculate
            }
        else:
            return {
                "status": "skipped",
                "reason": "Pose keypoints not available"
            }
    
    async def _execute_standards_comparison(self, step_info: Dict[str, Any]) -> Dict[str, Any]:
        """Execute FIG standards comparison step"""
        # Get metrics from metric extraction step
        metrics = self.workflow_state.get("metrics", {})
        
        if metrics and self.current_technique:
            comparison = self.memory_integration.compare_to_standards(
                technique=self.current_technique,
                metrics=metrics
            )
            
            # Add historical comparison if session history available
            if self.session_history:
                historical_comparison = self.session_history.compare_metrics(
                    current_metrics=metrics,
                    technique=self.current_technique,
                    activity=self.current_activity
                )
                comparison["historical"] = historical_comparison
                
                # Generate feedback with history
                feedback_with_history = self.session_history.get_feedback_with_history(
                    current_metrics=metrics,
                    technique=self.current_technique,
                    activity=self.current_activity or "unknown"
                )
                comparison["feedback_with_history"] = feedback_with_history
            
            self.workflow_state["analysis"] = comparison
            
            return {
                "status": "completed",
                "comparison": comparison,
                "all_standards_met": comparison.get("all_met", False)
            }
        else:
            return {
                "status": "skipped",
                "reason": "Metrics not available for comparison"
            }
    
    async def _send_step_update(self, agent, step_number: int, result: Dict[str, Any]):
        """Send step update to agent LLM"""
        try:
            step_info = next(
                (s for s in self.workflow_sequence if s["step"] == step_number),
                {}
            )
            
            update_text = f"**Workflow Step {step_number} Complete:**\n"
            update_text += f"Purpose: {step_info.get('purpose', 'N/A')}\n"
            update_text += f"Status: {result.get('status', 'unknown')}\n"
            
            if result.get("metrics"):
                update_text += f"\n**Metrics Calculated:**\n"
                for key, value in list(result["metrics"].items())[:5]:
                    update_text += f"- {key}: {value:.2f}\n"
            
            if result.get("comparison"):
                comp = result["comparison"]
                update_text += f"\n**Standards Comparison:**\n"
                update_text += f"All standards met: {comp.get('all_met', False)}\n"
                if comp.get("gaps"):
                    update_text += f"Gaps found: {len(comp['gaps'])}\n"
                
                # Include historical feedback if available
                if comp.get("feedback_with_history"):
                    update_text += f"\n{comp['feedback_with_history']}\n"
            
            await agent.llm.simple_response(text=update_text)
        except Exception as e:
            logger.error(f"❌ Error sending step update: {e}")
    
    def add_transcript_entry(self, role: str, content: str):
        """
        Add an entry to the call transcript.
        
        Args:
            role: "user" or "assistant"
            content: Message content
        """
        entry = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.transcript.append(entry)
        
        # Also update in workflow state
        if "transcript" not in self.workflow_state:
            self.workflow_state["transcript"] = []
        self.workflow_state["transcript"].append(entry)
        
        logger.debug(f"📝 Added {role} message to transcript: {content[:50]}...")
    
    def set_call_id(self, call_id: str):
        """Set the call ID for this workflow"""
        self.call_id = call_id
        if "call_id" not in self.workflow_state:
            self.workflow_state["call_id"] = call_id
    
    def process_frame_for_metrics(
        self,
        frame: np.ndarray,
        timestamp: Optional[float] = None
    ):
        """
        Process a frame to extract pose keypoints and calculate metrics.
        This is called during video stream processing.
        
        Args:
            frame: Video frame (BGR format, numpy array)
            timestamp: Optional timestamp for the frame
        """
        # Track call count for logging
        if not hasattr(self, '_process_frame_count'):
            self._process_frame_count = 0
        self._process_frame_count += 1
        
        if self._process_frame_count == 1 or self._process_frame_count % 30 == 0:
            print(f"🟢 [Workflow] process_frame_for_metrics() called (call #{self._process_frame_count})")
        
        if not self.cv_tools:
            if self._process_frame_count == 1 or self._process_frame_count % 30 == 0:
                print(f"🟢 [Workflow] ⚠️  No CV tools available")
            return
        
        pose_tool = self.cv_tools.get("pose_estimation")
        if not pose_tool:
            if self._process_frame_count == 1 or self._process_frame_count % 30 == 0:
                print(f"🟢 [Workflow] ⚠️  No pose estimation tool available")
            return
        
        try:
            # Check if keypoints are already in workflow state (from MetricsProcessor)
            # This avoids duplicate pose estimation
            keypoints = self.workflow_state.get("latest_pose_keypoints")
            
            if keypoints is None:
                # Only do pose estimation if keypoints aren't already available
                if self._process_frame_count == 1 or self._process_frame_count % 30 == 0:
                    print(f"🟢 [Workflow] 🎯 Extracting pose keypoints (call #{self._process_frame_count}) - keypoints not in state")
                
                # Extract pose keypoints from frame
                pose_result = pose_tool.estimate_pose(frame, method="hrnet")
                if "error" in pose_result:
                    # Fallback to YOLO
                    if self._process_frame_count == 1 or self._process_frame_count % 30 == 0:
                        print(f"🟢 [Workflow] ⚠️  HRNet failed, trying YOLO fallback")
                    pose_result = pose_tool.estimate_pose(frame, method="yolo")
                
                if "keypoints" in pose_result and pose_result["keypoints"]:
                    keypoints = pose_result["keypoints"]
                    # Store keypoints for metric extraction
                    self.workflow_state["latest_pose_keypoints"] = keypoints
                    self.workflow_state["latest_frame_timestamp"] = timestamp
                else:
                    if self._process_frame_count == 1 or self._process_frame_count % 30 == 0:
                        print(f"🟢 [Workflow] ⚠️  No keypoints extracted from pose estimation")
                    return
            else:
                # Keypoints already available from MetricsProcessor
                if self._process_frame_count == 1 or self._process_frame_count % 30 == 0:
                    keypoint_count = len(keypoints) if isinstance(keypoints, (list, dict)) else 0
                    print(f"🟢 [Workflow] ✅ Using existing keypoints from MetricsProcessor! Count: {keypoint_count}")
            
            if keypoints:
                if self._process_frame_count == 1 or self._process_frame_count % 30 == 0:
                    keypoint_count = len(keypoints) if isinstance(keypoints, (list, dict)) else 0
                    print(f"🟢 [Workflow] ✅ Keypoints ready! Count: {keypoint_count}")
                
                # Ensure timestamp is set
                if timestamp is None:
                    timestamp = self.workflow_state.get("latest_frame_timestamp") or time.time()
                self.workflow_state["latest_frame_timestamp"] = timestamp
                
                # Calculate metrics if we have user requests or default metrics
                metrics_to_calculate = self.user_requests
                if not metrics_to_calculate:
                    # Default to base metrics based on activity
                    if self.current_activity == "gymnastics":
                        metrics_to_calculate = [
                            "height off floor",
                            "impact force",
                            "landing bend angles",
                            "knee straightness",
                            "rotations"
                        ]
                    elif self.current_activity == "posture":
                        metrics_to_calculate = [
                            "rounded back",
                            "arched back",
                            "hunched shoulders",
                            "forward head posture",
                            "hyperextended knees",
                            "bowed knees",
                            "hip alignment"
                        ]
                    else:
                        metrics_to_calculate = [
                            "height off floor",
                            "impact force",
                            "landing bend angles",
                            "knee straightness"
                        ]
                
                # Get previous keypoints for velocity/acceleration calculations
                previous_keypoints = self.workflow_state.get("previous_pose_keypoints")
                
                if self._process_frame_count == 1 or self._process_frame_count % 30 == 0:
                    print(f"🟢 [Workflow] 🧮 Calculating metrics (call #{self._process_frame_count})")
                    print(f"🟢 [Workflow]    Technique: {self.current_technique}")
                    print(f"🟢 [Workflow]    Metrics to calculate: {len(metrics_to_calculate)}")
                
                # Calculate metrics
                metrics = self.technique_metrics.calculate_metrics(
                    keypoints=keypoints,
                    technique=self.current_technique or "unknown",
                    user_requests=metrics_to_calculate,
                    frame_timestamp=timestamp,
                    previous_frame_keypoints=previous_keypoints
                )
                
                if self._process_frame_count == 1 or self._process_frame_count % 30 == 0:
                    print(f"🟢 [Workflow] ✅ Metrics calculated! Count: {len(metrics) if metrics else 0}")
                    if metrics:
                        sample_keys = list(metrics.keys())[:5]
                        print(f"🟢 [Workflow]    Sample metrics: {sample_keys}")
                
                # Merge with existing metrics (accumulate across frames)
                existing_metrics = self.workflow_state.get("metrics", {})
                if existing_metrics:
                    # For metrics that should be accumulated (like rotations), keep max/sum
                    # For others, use latest value
                    for key, value in metrics.items():
                        if "rotation" in key.lower() and "total" in key.lower():
                            # Accumulate rotation metrics
                            if key in existing_metrics:
                                existing_metrics[key] = max(existing_metrics[key], value)
                            else:
                                existing_metrics[key] = value
                        elif "peak" in key.lower():
                            # Keep peak values
                            if key in existing_metrics:
                                existing_metrics[key] = max(existing_metrics[key], value)
                            else:
                                existing_metrics[key] = value
                        else:
                            # Use latest value
                            existing_metrics[key] = value
                    self.workflow_state["metrics"] = existing_metrics
                else:
                    self.workflow_state["metrics"] = metrics
                
                # Store previous keypoints for next calculation
                self.workflow_state["previous_pose_keypoints"] = keypoints.copy() if keypoints else None
                
                if self._process_frame_count == 1 or self._process_frame_count % 30 == 0:
                    total_metrics = len(self.workflow_state.get("metrics", {}))
                    print(f"🟢 [Workflow] 📊 Total metrics in state: {total_metrics}")
                
                logger.debug(f"📊 Calculated {len(metrics)} metrics from frame")
            else:
                if self._process_frame_count == 1 or self._process_frame_count % 30 == 0:
                    print(f"🟢 [Workflow] ⚠️  No keypoints in pose result (call #{self._process_frame_count})")
                
        except Exception as e:
            print(f"🟢 [Workflow] ❌ ERROR in process_frame_for_metrics (call #{self._process_frame_count}): {e}")
            logger.error(f"Error processing frame for metrics: {e}", exc_info=True)
    
    def add_overlay_frame(
        self,
        frame: np.ndarray,
        fps: float = 30.0,
        timestamp: Optional[float] = None
    ):
        """
        Add a frame with overlays to the workflow state for video output.
        Also processes the frame to extract pose and calculate metrics.
        
        Args:
            frame: Frame with overlays (BGR format, numpy array)
            fps: Frames per second
            timestamp: Optional timestamp for the frame
        """
        if "frames" not in self.workflow_state:
            self.workflow_state["frames"] = []
        
        self.workflow_state["frames"].append({
            "frame": frame.copy() if isinstance(frame, np.ndarray) else frame,
            "fps": fps,
            "timestamp": timestamp or len(self.workflow_state["frames"]) / fps
        })
        
        # Process frame to extract pose and calculate metrics
        self.process_frame_for_metrics(frame, timestamp)
    
    def get_workflow_summary(self) -> Dict[str, Any]:
        """Get summary of workflow execution"""
        return {
            "technique": self.current_technique,
            "user_requests": self.user_requests,
            "total_steps": len(self.workflow_sequence),
            "completed_steps": len(self.completed_steps),
            "pending_steps": len([t for t in self.pending_tasks if t["status"] == "pending"]),
            "metrics": self.workflow_state.get("metrics", {}),
            "analysis": self.workflow_state.get("analysis", {}),
            "workflow_state": self.workflow_state
        }







