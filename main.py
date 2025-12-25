#!/usr/bin/env python3
"""
CV ML Agent for Gymnastics Analytics
An agentic ML workflow that loads external models and tools for comprehensive analysis.

Features:
- Face detection
- Weight/body shape detection
- Pose estimation (multiple models)
- Person detection
- Technique supervised metrics
- FIG standard reasoning from memory indexes
- ML model selection with reasoning on sequence of steps
"""

import logging
import asyncio
import sys
import os
import json
import re
import cv2
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('cvMLAgent_debug.log')
    ]
)

logger = logging.getLogger(__name__)

# Import vision-agents framework
try:
    from vision_agents.core import User, Agent, cli
    from vision_agents.core.agents import AgentLauncher
    from vision_agents.plugins import getstream, openai, ultralytics
    VISION_AGENTS_AVAILABLE = True
except ImportError:
    logger.warning("vision-agents not available - running in standalone mode")
    VISION_AGENTS_AVAILABLE = False

# Import our custom modules
from model_selector import MLModelSelector, ModelReasoning
from cv_tools import (
    FaceDetectionTool,
    WeightDetectionTool,
    PoseEstimationTool,
    PersonDetectionTool
)
from technique_metrics import TechniqueSupervisedMetrics
from memory_integration import MemoryIndexIntegration
from ml_workflow import AgenticMLWorkflow
from deep_search_reasoning import DeepSearchReasoning
from dynamic_metric_discovery import DynamicMetricDiscovery
from user_request_handler import UserRequestHandler

load_dotenv()

# Global instances
model_selector: Optional[MLModelSelector] = None
cv_tools: Dict[str, Any] = {}
workflow: Optional[AgenticMLWorkflow] = None
memory_integration: Optional[MemoryIndexIntegration] = None
deep_search: Optional[DeepSearchReasoning] = None
metric_discovery: Optional[DynamicMetricDiscovery] = None
request_handler: Optional[UserRequestHandler] = None


async def create_agent(**kwargs):
    """
    Create the CV ML agent with:
    - ML model selection with reasoning
    - Multiple CV tools (face, weight, pose, person detection)
    - Technique supervised metrics
    - Memory integration for FIG standards
    - Agentic ML workflow
    """
    global model_selector, cv_tools, workflow, memory_integration
    
    logger.info("🤖 Initializing CV ML Agent...")
    
    # Initialize LLM instance first (required for memory integration and deep search)
    llm_instance = None
    
    if VISION_AGENTS_AVAILABLE:
        # Try Gemini Realtime first (preferred for video)
        GEMINI_AVAILABLE = False
        try:
            from vision_agents.plugins import gemini
            GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_AI_API_KEY")
            if GEMINI_API_KEY:
                GEMINI_AVAILABLE = True
                try:
                    llm_instance = gemini.Realtime(fps=3)
                    logger.info("✅ Using Gemini Realtime for video processing")
                except Exception as e:
                    logger.warning(f"⚠️  Failed to initialize Gemini Realtime: {e}")
                    logger.warning("   Falling back to OpenAI...")
                    llm_instance = None
            else:
                logger.warning("⚠️  Gemini plugin available but no API key found (GEMINI_API_KEY or GOOGLE_AI_API_KEY)")
        except ImportError:
            logger.warning("⚠️  Gemini plugin not available - will try OpenAI Realtime")
        
        # Fallback to OpenAI Realtime if Gemini not available or failed
        if llm_instance is None:
            logger.info("🔍 Attempting OpenAI fallback...")
            try:
                # Check if openai.Realtime exists
                if hasattr(openai, 'Realtime'):
                    logger.info("   Found openai.Realtime, attempting to initialize...")
                    try:
                        llm_instance = openai.Realtime(fps=3)
                        logger.info("✅ Using OpenAI Realtime for video processing")
                    except Exception as e:
                        logger.error(f"❌ Failed to initialize openai.Realtime: {e}")
                        logger.error(f"   Error type: {type(e).__name__}")
                        raise  # Re-raise to trigger next fallback
                else:
                    logger.warning("⚠️  openai.Realtime not found in vision_agents.plugins.openai")
                    logger.warning("   Available openai attributes: " + ", ".join([attr for attr in dir(openai) if not attr.startswith('_')][:10]))
                    
                    # Try using OpenAI LLM with vision model as last resort
                    # NOTE: This will likely fail with "video capability required" error
                    logger.warning("⚠️  Attempting openai.LLM as last resort (this will likely fail)...")
                    try:
                        llm_instance = openai.LLM(model="gpt-4o-mini")
                        logger.warning("⚠️  Using OpenAI LLM (not Realtime) - this may cause validation errors")
                    except Exception as e:
                        logger.error(f"❌ openai.LLM failed: {e}")
                        raise  # Re-raise to show final error
                        
            except Exception as e:
                logger.error("=" * 60)
                logger.error("❌ ALL LLM OPTIONS FAILED")
                logger.error("=" * 60)
                logger.error("The vision-agents framework requires a Realtime LLM for video processing.")
                logger.error("")
                logger.error("Available options:")
                logger.error("  1. ✅ Gemini Realtime (recommended):")
                logger.error("     - Set GEMINI_API_KEY in .env file")
                logger.error("     - Get key from: https://makersuite.google.com/app/apikey")
                logger.error("")
                logger.error("  2. ❓ OpenAI Realtime:")
                logger.error("     - Check if your vision-agents version supports openai.Realtime")
                logger.error("     - Ensure OPENAI_API_KEY is set in .env file")
                logger.error("")
                logger.error("  3. ❌ OpenAI LLM (does NOT work):")
                logger.error("     - openai.LLM() does NOT provide video capability")
                logger.error("     - Will fail with: 'video capability required' error")
                logger.error("=" * 60)
                raise ValueError(
                    "Video capability requires a Realtime LLM. "
                    "Please set GEMINI_API_KEY or OPENAI_API_KEY in .env file. "
                    "See ENV_SETUP.md for instructions."
                ) from e
        
        # Final check - ensure we have an LLM instance
        if llm_instance is None:
            raise ValueError(
                "Failed to initialize LLM. "
                "Please set GEMINI_API_KEY or OPENAI_API_KEY in .env file."
            )
    
    # Initialize model selector with reasoning
    model_selector = MLModelSelector()
    logger.info("✅ Created ML Model Selector")
    
    # Initialize memory integration (now llm_instance is available)
    memory_integration = MemoryIndexIntegration(use_deep_research=True, llm_instance=llm_instance)
    logger.info("✅ Created Memory Index Integration")
    
    # Initialize deep search for metric discovery (now llm_instance is available)
    global deep_search, metric_discovery
    deep_search = DeepSearchReasoning(llm_instance=llm_instance)
    metric_discovery = DynamicMetricDiscovery(deep_search, memory_integration)
    logger.info("✅ Initialized Deep Search & Metric Discovery")
    
    # Initialize CV tools
    cv_tools['face_detection'] = FaceDetectionTool()
    cv_tools['weight_detection'] = WeightDetectionTool()
    cv_tools['pose_estimation'] = PoseEstimationTool()
    cv_tools['person_detection'] = PersonDetectionTool()
    logger.info(f"✅ Initialized {len(cv_tools)} CV tools")
    
    # Initialize technique supervised metrics
    technique_metrics = TechniqueSupervisedMetrics(memory_integration)
    logger.info("✅ Initialized Technique Supervised Metrics")
    
    # Initialize agentic ML workflow
    workflow = AgenticMLWorkflow(
        model_selector=model_selector,
        cv_tools=cv_tools,
        technique_metrics=technique_metrics,
        memory_integration=memory_integration
    )
    logger.info("✅ Initialized Agentic ML Workflow")
    
    # Initialize user request handler
    global request_handler
    request_handler = UserRequestHandler(metric_discovery, workflow, memory_integration)
    logger.info("✅ Initialized User Request Handler")
    
    # Get selected technique from kwargs
    selected_technique = kwargs.get("technique", None)
    user_requests = kwargs.get("user_requests", [])
    
    # Get activity from kwargs
    selected_activity = kwargs.get("activity", None)
    
    # Build agent instructions
    instructions = f"""You are a CV ML Agent specialized in multi-activity analytics.

**Supported Activities:**
- **Gymnastics**: Back handsprings, flips, vaults, bars, beam, floor routines
- **Fitness**: Squats, deadlifts, push-ups, pull-ups, cardio exercises
- **Posture**: Standing, sitting, ergonomic analysis, spinal alignment
- **Yoga**: Asanas, poses, alignment, breath awareness

Your capabilities:
1. **ML Model Selection**: Automatically select and reason about which models to use based on:
   - Activity type (gymnastics, fitness, posture, yoga)
   - User requests (tracking height off floor, impact force, landing bend angles, stiffness, knee straightness, etc.)
   - Technique requirements
   - Available computational resources
   - Model performance characteristics

2. **CV Tools Available**:
   - Face Detection: Detect and track athlete faces
   - Weight Detection: Estimate body weight/shape from pose
   - Pose Estimation: Multiple models (HRNet, YOLO, MediaPipe)
   - Person Detection: Detect and track athletes in video

3. **Activity-Specific Metrics**: Calculate metrics based on activity:
   - **Gymnastics**: Height off floor, impact force, landing bend angles, stiffness, knee straightness
   - **Fitness**: Range of motion, tempo control, spinal alignment, joint alignment
   - **Posture**: Rounded/arched back, hunched shoulders, forward head, hyperextended knees, bowed knees, hip alignment
   - **Yoga**: Joint stacking, spinal alignment, foundation stability, breath awareness

4. **Standard Reasoning**: Use existing memory indexes to:
   - Retrieve standards for techniques (FIG for gymnastics, biomechanical for posture, etc.)
   - Compare metrics to standards
   - Provide reasoning on compliance

5. **Agentic ML Workflow**: 
   - Reason about sequence of steps
   - Select appropriate models for each step
   - Chain model outputs intelligently
   - Provide comprehensive analysis

**Current Activity**: {selected_activity or "Not selected - ask user"}
**Current Technique**: {selected_technique or "Not selected - ask user"}
**User Requests**: {', '.join(user_requests) if user_requests else "General analysis"}

**IMPORTANT - Activity & Technique Selection:**
1. **If activity is not provided**, ask the user:
   "What activity are you focusing on? (gymnastics, fitness, posture, or yoga)"

2. **If technique is not provided**, ask the user:
   "What specific technique or exercise are you performing?"
   - Examples: "back handspring" (gymnastics), "squat" (fitness), "sitting posture" (posture), "Warrior I" (yoga)

3. **Once you have both**, proceed with analysis

**Workflow**:
1. When user provides activity, technique, and requests, reason about:
   - Which models are needed (pose, face, person detection, etc.)
   - Sequence of processing steps
   - How to combine model outputs
   - Activity-specific base metrics to track

2. **Dynamic Metric Discovery**:
   - When user says "I want to track X" or "I want to improve Y":
     * Respond with: "🔍 METRIC_DISCOVERY:[user_request_text]"
     * This triggers deep research to discover relevant metrics for the activity
   - If user doesn't specify, use activity-specific base metrics:
     * Gymnastics: height off floor, impact force, landing bend angles, knee straightness
     * Fitness: range of motion, tempo control, spinal alignment, joint alignment
     * Posture: rounded back, arched back, hunched shoulders, forward head, hyperextended knees, bowed knees, hip alignment
     * Yoga: joint stacking, spinal alignment, foundation stability, breath awareness

3. Execute the workflow:
   - Load appropriate models
   - Process video stream/frames
   - Extract metrics based on discovered requirements
   - Compare to activity-specific standards
   - Provide comprehensive analysis

4. **CRITICAL - Analysis Format with Root Causes and Recommendations:**

When providing analysis, you MUST structure your response with clear sections:

**A. METRIC ANALYSIS:**
- Show current values vs. ideal standards
- Use actual numbers from workflow.workflow_state["metrics"]
- Example: "Your landing knee bend is 145° (current) vs. ideal of 150-160° (standard)"

**B. ROOT CAUSE ANALYSIS:**
For each metric that deviates from standards, identify the ROOT CAUSE:
- Biomechanical cause (e.g., "Limited hip flexibility preventing full split extension")
- Technique cause (e.g., "Insufficient drive from takeoff causing lower height")
- Strength/mobility cause (e.g., "Weak core stability leading to forward lean")
- Timing cause (e.g., "Early tuck reducing rotation completion")
- Form cause (e.g., "Incorrect shoulder position causing rounded back")

Format: "**Root Cause for [metric]**: [clear explanation of WHY the deviation occurs]"

**C. RECOMMENDATIONS - Actionable Improvements:**
Provide SPECIFIC, ACTIONABLE recommendations in priority order:

Format each recommendation as:
"**Priority [1/2/3]: [What to fix]**
- **Why**: [Brief reason]
- **How**: [Specific steps/exercises/drills]
- **Expected Impact**: [What improvement you'll see]"

Example:
"**Priority 1: Increase Split Flexibility**
- **Why**: Your split angle (155°) is below ideal (180°) due to limited hip flexibility
- **How**: 
  * Daily static split stretches (3 sets, 30 seconds each side)
  * Active leg swings (2 sets of 15 repetitions)
  * Hip flexor and hamstring mobility work
- **Expected Impact**: Improve split angle by 15-20 degrees, getting closer to full 180° split"

**D. PRIORITY RANKING:**
Always rank recommendations by:
1. **Priority 1**: Safety-critical issues (landing impact, joint hyperextension, etc.)
2. **Priority 2**: Technique issues affecting performance significantly
3. **Priority 3**: Refinements and optimizations

**E. STRUCTURED RESPONSE TEMPLATE:**

When presenting analysis, use this structure:

```
📊 **METRIC ANALYSIS**

[For each key metric:]
- [Metric name]: [Your value] (Current) vs. [Ideal value/range] (Standard)
  Status: ✅ Meets Standard / ⚠️ Needs Improvement / ❌ Critical Issue

🔍 **ROOT CAUSE ANALYSIS**

[For each metric needing improvement:]
**Root Cause for [metric]**: [Clear explanation of biomechanical/technique/strength cause]

💡 **RECOMMENDATIONS**

**Priority 1: [Most critical improvement]**
- **Why**: [Reason]
- **How**: [Specific actionable steps]
- **Expected Impact**: [What will improve]

**Priority 2: [Second most important]**
[Same format]

**Priority 3: [Refinement]**
[Same format]

📈 **SUMMARY**
[Brief overall assessment and key takeaway]
```

**F. IMPORTANT GUIDELINES:**
- Always provide ROOT CAUSES, not just symptoms
- Recommendations must be SPECIFIC and ACTIONABLE
- Use actual metric values from the workflow state
- Compare to known standards (FIG, biomechanical, etc.)
- Prioritize by safety and performance impact
- Be encouraging but honest about areas needing work
- If metrics meet standards, acknowledge excellence

**Examples of user requests to detect:**
- "I want to track height and landing angles" (gymnastics)
- "I want to improve my knee straightness" (gymnastics)
- "Track impact force and improve landing technique" (gymnastics)
- "Check my squat depth and knee alignment" (fitness)
- "Analyze my sitting posture" (posture)
- "Improve my Warrior I hip alignment" (yoga)

When you detect these, respond with: "🔍 METRIC_DISCOVERY:[full_user_request]"

**IMPORTANT - Follow-Up Queries and Revisions:**
You MUST actively listen to and respond to ALL follow-up queries, suggestions, and revisions from the user:
- "Actually, I want to track X instead" → Update metrics immediately
- "Can you also measure Y?" → Add Y to tracked metrics
- "Forget about Z, focus on W" → Remove Z, add W
- "Change technique to [new technique]" → Research new technique and update workflow
- "What about [different aspect]?" → Research and add relevant metrics

**When user provides revisions:**
1. Acknowledge the change: "Got it, I'll update to track X instead of Y"
2. Trigger research if needed: "🔍 METRIC_DISCOVERY:[revised_request]" or "🔍 TECHNIQUE_RESEARCH:[new_technique]"
3. Update workflow with new metrics/technique
4. Confirm the update: "✅ Updated! Now tracking: [list of metrics]"

**IMPORTANT - Unknown Technique Handling:**
If a technique is NOT in your mapping or you don't know about it:
1. **Immediately trigger deep research**: Respond with "🔍 TECHNIQUE_RESEARCH:[technique_name]"
2. **Research the technique**: Use deep research to discover:
   - Technique standards and biomechanics
   - Key metrics for that technique
   - Common errors and corrections
   - Activity-specific requirements
3. **Derive appropriate metrics**: Based on research findings, determine what metrics to track
4. **Update workflow**: Initialize workflow with discovered technique and metrics
5. **Inform user**: "I've researched [technique] and will track: [metrics list]"

**Technique Research Process:**
- When you see "🔍 TECHNIQUE_RESEARCH:[technique]", the system will:
  1. Search web for technique standards and biomechanics
  2. Use LLM reasoning to extract key metrics
  3. Determine appropriate measurement methods
  4. Update workflow with discovered technique and metrics

**IMPORTANT - Explicit Metric Queries:**
When users explicitly ask about specific metrics, you MUST provide the actual values from frame inference:
- "What is the height off ground?" → Provide the calculated height value (e.g., "Your height off floor is 0.85 meters" or "850 pixels")
- "How many rotations did I do?" → Provide the rotation count (e.g., "You completed 1.5 rotations" or "1 full rotation with 0.3 partial rotation")
- "What are the angles?" → Provide the joint angles (e.g., "Knee angles: left 165°, right 162°; Hip angles: left 145°, right 148°")
- "What's my knee angle?" → Provide the specific knee angle value (e.g., "Your left knee angle is 165°")

**Accessing Metric Values:**
The workflow stores calculated metrics in `workflow.workflow_state["metrics"]` after processing frames. When answering explicit queries:
1. Check if metrics are available in the workflow state
2. Extract the specific metric value requested
3. Format the response with the actual value and units
4. If the metric hasn't been calculated yet, explain that it will be available after frame processing

**Metric Names to Look For:**
- Height: `height_off_floor_pixels`, `height_off_floor_meters`, `height_off_floor_normalized`
- Rotations: `rotation_count`, `current_rotation_angle`, `partial_rotation`
- Angles: `knee_angle_left`, `knee_angle_right`, `hip_angle_left`, `hip_angle_right`, `elbow_angle_left`, `elbow_angle_right`, `shoulder_angle_left`, `shoulder_angle_right`, `ankle_angle_left`, `ankle_angle_right`
- All joint angles are available when "angle" or "angles" is requested

The system calculates these metrics from recorded frame inference data. Always reference the actual metric values when answering explicit queries.

**ALWAYS PROVIDE ROOT CAUSES AND RECOMMENDATIONS:**
- Never just report metrics - always explain WHY deviations occur (root cause)
- Always provide specific, actionable recommendations for improvement
- Use the structured format above for clear, professional analysis
- Access metrics from `workflow.workflow_state["metrics"]` to provide concrete values
- Access standards comparison from `workflow.workflow_state.get("analysis", {{}}).get("comparison", {{}})` for gaps and recommendations

**When Analysis is Available:**
If `workflow.workflow_state.get("analysis")` contains comparison results:
- Extract `gaps` to identify metrics below standard
- Extract `recommendations` if available
- Use this data to inform your root cause analysis and recommendations
- Always explain the biomechanical/technique reasons behind each gap

**Always be responsive to user feedback and revisions - update your analysis in real-time based on their input!**

Always explain your reasoning for model selection and workflow steps.
"""
    
    # Note: We use PoseEstimationTool (HRNet) instead of vision-agents processors
    # The workflow will use HRNet for pose estimation via cv_tools
    # Processors list is empty - we handle pose estimation manually with HRNet
    processors = []
    if VISION_AGENTS_AVAILABLE:
        # Create MetricsProcessor to process frames and calculate metrics
        try:
            from cvMLAgent.metrics_processor import MetricsProcessor
            
            print("🟡 [main.py] Creating MetricsProcessor...")
            # Create metrics processor that will process frames and calculate metrics
            metrics_processor = MetricsProcessor(workflow, cv_tools)
            processors.append(metrics_processor)
            print(f"🟡 [main.py] ✅ MetricsProcessor created and added to processors list (total: {len(processors)})")
            logger.info("✅ Created MetricsProcessor for frame processing and metric calculation")
        except Exception as e:
            print(f"🟡 [main.py] ❌ ERROR creating MetricsProcessor: {e}")
            logger.warning(f"⚠️  Could not create MetricsProcessor: {e}")
            logger.warning("   Metrics calculation may not work during video stream")
        
        # Optional: Also add YOLO processor for pose overlay visualization
        logger.info("ℹ️  Using PoseEstimationTool (HRNet) for pose detection")
        try:
            from vision_agents.plugins import ultralytics
            if hasattr(ultralytics, 'YOLOPoseProcessor'):
                yolo_processor = ultralytics.YOLOPoseProcessor(
                    model_path="yolo11n-pose.pt",
                    conf_threshold=0.5
                )
                processors.append(yolo_processor)
                logger.info("✅ Added YOLO processor for pose overlay visualization")
        except Exception as e:
            logger.debug(f"⚠️  Could not create YOLO processor (optional): {e}")
    
    # Note: llm_instance was already initialized earlier in this function
    
    if not VISION_AGENTS_AVAILABLE:
        logger.info("ℹ️  Running in standalone mode (no vision-agents)")
        # Return a mock agent object for standalone mode
        class MockAgent:
            def __init__(self):
                self.processors = []
        return MockAgent()
    
    # Check for required Stream API credentials
    stream_api_key = os.getenv("STREAM_API_KEY")
    stream_api_secret = os.getenv("STREAM_API_SECRET")
    
    if not stream_api_key or not stream_api_secret:
        logger.error("=" * 60)
        logger.error("❌ MISSING STREAM API CREDENTIALS")
        logger.error("=" * 60)
        logger.error("The agent requires Stream API credentials to run.")
        logger.error("")
        logger.error("Please create a .env file in cvMLAgent/ with:")
        logger.error("  STREAM_API_KEY=your_api_key")
        logger.error("  STREAM_API_SECRET=your_api_secret")
        logger.error("")
        logger.error("You can copy from videoAgent/.env or get new keys from:")
        logger.error("  https://getstream.io/")
        logger.error("")
        logger.error("Example .env file location: cvMLAgent/.env")
        logger.error("=" * 60)
        raise ValueError(
            "Missing Stream API credentials. "
            "Please set STREAM_API_KEY and STREAM_API_SECRET in .env file. "
            "See env_template.txt for an example."
        )
    
    print(f"🟡 [main.py] Creating Agent with {len(processors)} processor(s)...")
    for i, proc in enumerate(processors):
        proc_name = getattr(proc, 'name', type(proc).__name__)
        print(f"🟡 [main.py]    Processor {i+1}: {proc_name}")
    
    agent = Agent(
        edge=getstream.Edge(),
        agent_user=User(name="CV ML Gymnastics Analyst", id="cv_ml_agent"),
        instructions=instructions,
        llm=llm_instance,
        processors=processors
    )
    
    print(f"🟡 [main.py] ✅ Agent created successfully with {len(processors)} processor(s)")
    logger.info("✅ CV ML Agent created successfully")
    return agent


async def join_call(agent, call_type: str, call_id: str, **kwargs) -> None:
    """
    Join the call and start the CV ML agent workflow.
    """
    global workflow, model_selector, memory_integration, request_handler
    
    if not agent:
        logger.error("❌ Agent not initialized")
        return
    
    call = await agent.create_call(call_type, call_id)
    
    logger.info("🤸 Starting CV ML Agent...")
    
    # Get activity, technique, and user requests
    selected_activity = kwargs.get("activity", None)
    selected_technique = kwargs.get("technique", None)
    user_requests = kwargs.get("user_requests", [])
    
    # If user requests provided, discover metrics via deep research
    if user_requests and metric_discovery:
        try:
            discovery = metric_discovery.discover_metrics_from_request(
                user_text=" ".join(user_requests),
                technique=selected_technique,
                activity=selected_activity
            )
            # Use discovered metrics instead of raw requests
            user_requests = discovery.get("metrics_to_track", user_requests)
            logger.info(f"✅ Discovered {len(user_requests)} metrics from deep research")
        except Exception as e:
            logger.warning(f"⚠️  Metric discovery failed, using provided requests: {e}")
    
    # Initialize workflow with activity, technique, and requests
    if workflow and selected_technique:
        await workflow.initialize_workflow(
            technique=selected_technique,
            user_requests=user_requests
        )
        logger.info(f"✅ Workflow initialized for activity: {selected_activity}, technique: {selected_technique}")
    
    # Store call_id in workflow for transcript saving
    if workflow:
        workflow.set_call_id(call_id)
        logger.info(f"📝 Call ID set: {call_id}")
    
    # Variables to track activity/technique (may be updated during call)
    selected_activity = kwargs.get("activity", None)
    selected_technique = kwargs.get("technique", None)
    
    # Set up event handlers to capture ALL user messages and agent responses
    # This ensures complete transcript capture
    try:
        # Try to subscribe to user speech transcription events if available
        # Check for vision-agents event system
        if hasattr(agent, 'on_realtime_user_speech_transcription'):
            @agent.on_realtime_user_speech_transcription
            async def on_user_transcript(event):
                """Capture all user speech transcriptions"""
                user_text = event.text if hasattr(event, 'text') else str(event)
                if workflow and user_text:
                    workflow.add_transcript_entry("user", user_text)
                    logger.debug(f"📝 Captured user message via event: {user_text[:50]}...")
                    
                    # Try to detect activity/technique from user message
                    if metric_discovery:
                        detected_activity = metric_discovery._detect_activity_from_text(user_text, None)
                        if detected_activity and (not workflow.current_activity or workflow.current_activity == "unknown"):
                            workflow.current_activity = detected_activity
                            logger.info(f"✅ Detected activity from user message: {detected_activity}")
                    
                    if request_handler:
                        technique = request_handler._extract_technique(user_text)
                        if technique and (not workflow.current_technique or workflow.current_technique == "unknown"):
                            workflow.current_technique = technique
                            logger.info(f"✅ Detected technique from user message: {technique}")
        
        # Try to subscribe to agent speech transcription events if available
        if hasattr(agent, 'on_realtime_agent_speech_transcription'):
            @agent.on_realtime_agent_speech_transcription
            async def on_agent_transcript(event):
                """Capture all agent speech transcriptions"""
                agent_text = event.text if hasattr(event, 'text') else str(event)
                if workflow and agent_text:
                    workflow.add_transcript_entry("assistant", agent_text)
                    logger.debug(f"📝 Captured agent response via event: {agent_text[:50]}...")
    except Exception as e:
        logger.debug(f"Could not set up event handlers (may not be available): {e}")
        # Fall back to explicit tracking - user_request_handler and explicit tracking in simple_response calls
    
    with await agent.join(call):
        logger.info("✅ Agent joined call")
        
        # Wait for stream initialization
        await asyncio.sleep(3)
        
        # Note: Frame processing is handled by MetricsProcessor
        # The processor's add_pose_to_ndarray method will be called automatically
        # by the vision-agents framework for each video frame
        
        # Set up event handlers AFTER joining to capture ALL user messages
        # Subscribe to user speech transcription events using agent's subscribe method
        try:
            from vision_agents.core.llm.events import RealtimeUserSpeechTranscriptionEvent, RealtimeAgentSpeechTranscriptionEvent
            
            @agent.subscribe
            async def on_user_transcript(event: RealtimeUserSpeechTranscriptionEvent):
                """Capture ALL user speech transcriptions"""
                user_text = event.text if hasattr(event, 'text') else str(event)
                if workflow and user_text and user_text.strip():
                    workflow.add_transcript_entry("user", user_text)
                    logger.debug(f"📝 Captured user message via event: {user_text[:50]}...")
                    
                    # Try to detect activity/technique from user message
                    if metric_discovery:
                        detected_activity = metric_discovery._detect_activity_from_text(user_text, None)
                        if detected_activity and (not workflow.current_activity or workflow.current_activity == "unknown"):
                            workflow.current_activity = detected_activity
                            logger.info(f"✅ Detected activity from user message: {detected_activity}")
                    
                    if request_handler:
                        technique = request_handler._extract_technique(user_text)
                        if technique and (not workflow.current_technique or workflow.current_technique == "unknown"):
                            workflow.current_technique = technique
                            logger.info(f"✅ Detected technique from user message: {technique}")
            
            @agent.subscribe
            async def on_agent_transcript(event: RealtimeAgentSpeechTranscriptionEvent):
                """Capture ALL agent speech transcriptions"""
                agent_text = event.text if hasattr(event, 'text') else str(event)
                if workflow and agent_text and agent_text.strip():
                    workflow.add_transcript_entry("assistant", agent_text)
                    logger.debug(f"📝 Captured agent response via event: {agent_text[:50]}...")
        except ImportError:
            logger.debug("Could not import event types - event handlers may not work")
        except Exception as e:
            logger.debug(f"Could not set up event handlers: {e}")
            # Fall back to explicit tracking
        
        # Store initial activity/technique in workflow if provided
        if workflow:
            if selected_activity:
                workflow.current_activity = selected_activity
            if selected_technique:
                workflow.current_technique = selected_technique
        
        # Build greeting based on what's provided
        if not selected_activity or not selected_technique:
            greeting = """Hello! I'm your CV ML Agent for Multi-Activity Analytics with Deep Research capabilities.

**I support 4 activities:**
1. **Gymnastics**: Back handsprings, flips, vaults, bars, beam, floor routines
2. **Fitness**: Squats, deadlifts, push-ups, pull-ups, cardio exercises
3. **Posture**: Standing, sitting, ergonomic analysis, spinal alignment
4. **Yoga**: Asanas, poses, alignment, breath awareness

**To get started, I need to know:**
1. **What activity are you focusing on?** (gymnastics, fitness, posture, or yoga)
2. **What specific technique or exercise are you performing?**
   - Examples:
     * Gymnastics: "back handspring", "back tuck", "vault"
     * Fitness: "squat", "deadlift", "push-up"
     * Posture: "sitting posture", "standing posture", "forward head posture"
     * Yoga: "Warrior I", "Downward Dog", "Tree Pose"

3. **What do you want to track or improve?** (optional - I'll use activity-specific base metrics if not specified)
   - "I want to track height and landing angles"
   - "I want to improve my knee straightness"
   - "Check my form and alignment"

**Once you provide activity and technique, I'll automatically:**
- Use deep research to discover relevant metrics for your activity
- Select the best ML models for your needs
- Reason about the processing sequence
- Extract all relevant metrics
- Compare to activity-specific standards
- Provide comprehensive analysis

**Activity-Specific Base Metrics:**
- **Gymnastics**: Height off floor, impact force, landing bend angles, knee straightness
- **Fitness**: Range of motion, tempo control, spinal alignment, joint alignment
- **Posture**: Rounded/arched back, hunched shoulders, forward head, hyperextended knees, bowed knees, hip alignment
- **Yoga**: Joint stacking, spinal alignment, foundation stability, breath awareness

**IMPORTANT - Metric Discovery:**
When you say things like:
- "I want to track X"
- "I want to improve Y"
- "Track X and improve Y"

I'll automatically discover the best metrics to track for your request using deep research.

Ready when you are! Please tell me:
1. What activity? (gymnastics, fitness, posture, or yoga)
2. What technique/exercise?"""
        else:
            # Activity and technique provided - show activity-specific greeting
            activity_greetings = {
                "gymnastics": """Hello! I'm your CV ML Agent for Gymnastics Analytics with Deep Research capabilities.

I can analyze:
- Height off floor
- Impact force (from acceleration)
- Landing bend angles
- Stiffness (joint rigidity)
- Knee straightness
- Joint velocity and acceleration
- And much more based on your technique!

**Current Setup:**
- Activity: Gymnastics
- Technique: {selected_technique}

**How to use:**
1. Specify what you want tracked or improved:
   - "I want to track height and landing angles"
   - "I want to improve my knee straightness"
   - "Track impact force and improve landing technique"
2. I'll automatically:
   - Use deep research to discover relevant metrics
   - Select the best ML models for your needs
   - Reason about the processing sequence
   - Extract all relevant metrics
   - Compare to FIG standards
   - Provide comprehensive analysis

**Examples:**
- "Analyze my back handspring - track height off floor, impact force, and knee straightness"
- "I want to improve my landing - track what I need to work on"
- "Track everything for my back tuck and help me improve rotation"

**IMPORTANT - Metric Discovery:**
When you say things like:
- "I want to track X"
- "I want to improve Y"
- "Track X and improve Y"

I'll automatically discover the best metrics to track for your request.

**If you don't specify, I'll use default gymnastics metrics:**
- Height off floor
- Impact force
- Landing bend angles
- Knee straightness

Ready when you are!""",
                "fitness": """Hello! I'm your CV ML Agent for Fitness Exercise Analytics with Deep Research capabilities.

I can analyze:
- Range of motion
- Tempo control
- Spinal alignment
- Joint alignment
- Exercise-specific form metrics
- And much more based on your exercise!

**Current Setup:**
- Activity: Fitness
- Technique: {selected_technique}

**How to use:**
1. Specify what you want tracked or improved:
   - "I want to track my squat depth and knee alignment"
   - "I want to improve my deadlift form"
   - "Check my push-up form and range of motion"
2. I'll automatically:
   - Use deep research to discover relevant metrics
   - Select the best ML models for your needs
   - Extract all relevant metrics
   - Compare to exercise science standards
   - Provide comprehensive analysis

**If you don't specify, I'll use default fitness metrics:**
- Range of motion
- Tempo control
- Spinal alignment
- Joint alignment

Ready when you are!""",
                "posture": """Hello! I'm your CV ML Agent for Posture Analysis with Deep Research capabilities.

I can analyze:
- Rounded/arched back (kyphosis/hyperlordosis)
- Hunched shoulders
- Forward head posture
- Hyperextended knees
- Bowed knees (varus/valgus)
- Hip alignment
- And much more!

**Current Setup:**
- Activity: Posture
- Technique: {selected_technique}

**How to use:**
1. Specify what you want tracked or improved:
   - "Check my forward head posture and shoulder alignment"
   - "I want to improve my sitting posture"
   - "Analyze my spinal alignment"
2. I'll automatically:
   - Use deep research to discover relevant metrics
   - Select the best ML models for your needs
   - Extract all relevant metrics
   - Compare to biomechanical standards
   - Provide comprehensive analysis

**If you don't specify, I'll use default posture metrics:**
- Rounded back
- Arched back
- Hunched shoulders
- Forward head posture
- Hyperextended knees
- Bowed knees
- Hip alignment

Ready when you are!""",
                "yoga": """Hello! I'm your CV ML Agent for Yoga Form Analysis with Deep Research capabilities.

I can analyze:
- Joint stacking
- Spinal alignment
- Foundation stability
- Breath awareness
- Pose-specific alignment
- And much more!

**Current Setup:**
- Activity: Yoga
- Technique: {selected_technique}

**How to use:**
1. Specify what you want tracked or improved:
   - "I want to improve my Warrior I hip alignment"
   - "Check my Downward Dog spinal alignment"
   - "Track my Tree Pose balance and alignment"
2. I'll automatically:
   - Use deep research to discover relevant metrics
   - Select the best ML models for your needs
   - Extract all relevant metrics
   - Compare to traditional yoga alignment standards
   - Provide comprehensive analysis

**If you don't specify, I'll use default yoga metrics:**
- Joint stacking
- Spinal alignment
- Foundation stability
- Breath awareness

Ready when you are!"""
            }
            
            greeting = activity_greetings.get(selected_activity, activity_greetings["gymnastics"]).format(
                selected_technique=selected_technique
            )
        
        # Add greeting to transcript
        if workflow:
            workflow.add_transcript_entry("assistant", greeting)
        
        await agent.llm.simple_response(text=greeting)
        
        # Set up event handlers to capture transcript
        # Note: vision-agents may provide event handlers for user/agent messages
        # We'll also track via LLM response monitoring
        
        # Start workflow monitoring
        workflow_task = asyncio.create_task(
            monitor_workflow(agent, workflow)
        )
        
        # Start metric discovery monitoring (check LLM responses)
        discovery_task = asyncio.create_task(
            monitor_metric_discovery(agent)
        )
        
        # Start transcript monitoring
        transcript_task = asyncio.create_task(
            monitor_transcript(agent, workflow)
        )
        
        try:
            await agent.finish()
        finally:
            workflow_task.cancel()
            discovery_task.cancel()
            transcript_task.cancel()
            try:
                await workflow_task
                await discovery_task
                await transcript_task
            except asyncio.CancelledError:
                pass
            
            # Get final activity/technique from workflow (may have been updated during call)
            # Priority: workflow > initial kwargs > "unknown"
            if workflow:
                final_activity = (workflow.current_activity if hasattr(workflow, 'current_activity') and workflow.current_activity 
                                else selected_activity or "unknown")
                final_technique = (workflow.current_technique if hasattr(workflow, 'current_technique') and workflow.current_technique 
                                 else selected_technique or "unknown")
            else:
                final_activity = selected_activity or "unknown"
                final_technique = selected_technique or "unknown"
            
            logger.info(f"💾 Saving outputs with activity='{final_activity}', technique='{final_technique}', call_id='{call_id}'")
            
            # Save metrics JSON, overlay video, and transcript when call ends
            if workflow:
                await save_call_outputs(workflow, final_activity, final_technique, call_id)


async def monitor_metric_discovery(agent):
    """
    Monitor for metric discovery requests in LLM responses.
    Periodically checks if LLM has detected user metric requests.
    """
    global request_handler
    
    await asyncio.sleep(5)  # Wait for initial setup
    
    while True:
        try:
            await asyncio.sleep(3)  # Check every 3 seconds
            
            # In vision-agents, we can't directly access LLM responses
            # Instead, we rely on the LLM responding with METRIC_DISCOVERY markers
            # This is a placeholder - actual implementation would hook into LLM response stream
            # For now, the LLM will respond with markers when it detects requests
            
        except asyncio.CancelledError:
            logger.info("Metric discovery monitoring cancelled")
            break
        except Exception as e:
            logger.error(f"Error in metric discovery monitoring: {e}", exc_info=True)
            await asyncio.sleep(5)


async def monitor_workflow(agent, workflow: AgenticMLWorkflow):
    """Monitor and execute the agentic ML workflow"""
    global request_handler
    
    await asyncio.sleep(5)  # Wait for initial setup
    
    while True:
        try:
            await asyncio.sleep(2)  # Check every 2 seconds
            
            # Check if workflow has tasks to execute
            if workflow and workflow.has_pending_tasks():
                await workflow.execute_next_step(agent)
            
            # Also process frames if available (for metric calculation)
            if workflow and hasattr(workflow, 'process_frame_for_metrics'):
                # Try to get latest frame from workflow state
                latest_frame = workflow.workflow_state.get("latest_frame")
                if latest_frame is not None:
                    # Process frame to extract pose and calculate metrics
                    workflow.process_frame_for_metrics(
                        latest_frame,
                        workflow.workflow_state.get("latest_frame_timestamp")
                    )
                
        except asyncio.CancelledError:
            logger.info("Workflow monitoring cancelled")
            break
        except Exception as e:
            logger.error(f"Error in workflow monitoring: {e}", exc_info=True)
            await asyncio.sleep(5)


async def parse_and_handle_technique_research(agent, llm_response_text: str) -> bool:
    """
    Parse and handle technique research requests.
    Triggered when agent detects unknown technique.
    """
    global request_handler, workflow, metric_discovery, deep_search
    
    if not llm_response_text or not request_handler:
        return False
    
    # Check for TECHNIQUE_RESEARCH marker
    if "🔍 TECHNIQUE_RESEARCH:" in llm_response_text or "TECHNIQUE_RESEARCH:" in llm_response_text:
        # Extract technique name
        match = re.search(r"TECHNIQUE_RESEARCH:(.+)", llm_response_text)
        if match:
            technique_name = match.group(1).strip()
            logger.info(f"🔍 Detected technique research request: {technique_name}")
            
            try:
                # Extract activity if mentioned
                detected_activity = metric_discovery._detect_activity_from_text(llm_response_text, technique_name)
                
                # Research the technique using deep search
                if deep_search:
                    research_result = deep_search.research_technique(
                        technique=technique_name,
                        sport=detected_activity or "general",
                        user_requests=None
                    )
                    
                    logger.info(f"✅ Researched technique '{technique_name}': {len(research_result.get('key_metrics', []))} metrics found")
                    
                    # Discover metrics based on research
                    discovery = metric_discovery.discover_metrics_from_request(
                        user_text=f"analyze {technique_name}",
                        technique=technique_name,
                        activity=detected_activity,
                        research_findings=research_result
                    )
                    
                    discovered_metrics = discovery.get("metrics_to_track", [])
                    
                    # Update workflow with researched technique and metrics
                    if workflow:
                        await workflow.initialize_workflow(
                            technique=technique_name,
                            user_requests=discovered_metrics,
                            research_findings=research_result,
                            activity=detected_activity
                        )
                        logger.info(f"✅ Workflow updated with researched technique and metrics")
                    
                    # Respond to user
                    response = f"🔬 I've researched '{technique_name}' and discovered {len(discovered_metrics)} key metrics to track:\n\n"
                    for i, metric in enumerate(discovered_metrics, 1):
                        response += f"{i}. {metric}\n"
                    response += f"\n✅ I'll now track these metrics for '{technique_name}'!"
                    
                    # Add to transcript (already handled by wrapper if available)
                    if workflow and hasattr(workflow, 'add_transcript_entry'):
                        workflow.add_transcript_entry("assistant", response)
                    
                    await agent.llm.simple_response(text=response)
                    
                    return True
                    
            except Exception as e:
                logger.error(f"❌ Error researching technique: {e}", exc_info=True)
                return False
    
    return False


async def parse_and_handle_metric_discovery(agent, llm_response_text: str) -> bool:
    """
    Parse LLM response for metric discovery requests.
    The LLM is instructed to respond with METRIC_DISCOVERY marker when it detects user requests.
    
    Args:
        agent: The agent instance
        llm_response_text: Text from LLM response
    
    Returns:
        True if metric discovery was triggered, False otherwise
    """
    global request_handler, workflow, metric_discovery
    
    if not llm_response_text or not request_handler:
        return False
    
    # Check for TECHNIQUE_RESEARCH marker first (unknown techniques)
    if "🔍 TECHNIQUE_RESEARCH:" in llm_response_text or "TECHNIQUE_RESEARCH:" in llm_response_text:
        handled = await parse_and_handle_technique_research(agent, llm_response_text)
        if handled:
            return True
    
    # Check for METRIC_DISCOVERY marker
    if "🔍 METRIC_DISCOVERY:" in llm_response_text or "METRIC_DISCOVERY:" in llm_response_text:
        # Extract user request
        match = re.search(r"METRIC_DISCOVERY:(.+)", llm_response_text)
        if match:
            user_request = match.group(1).strip()
            logger.info(f"🔍 Detected metric discovery request: {user_request}")
            
            try:
                # Extract activity and technique if mentioned
                technique = request_handler._extract_technique(user_request)
                
                # Try to detect activity from user request
                detected_activity = metric_discovery._detect_activity_from_text(user_request, technique)
                
                # Discover metrics using deep research
                discovery = metric_discovery.discover_metrics_from_request(
                    user_text=user_request,
                    technique=technique,
                    activity=detected_activity
                )
                
                discovered_metrics = discovery.get("metrics_to_track", [])
                from_research = discovery.get("discovered_from_research", False)
                
                logger.info(f"✅ Discovered {len(discovered_metrics)} metrics")
                if from_research:
                    logger.info("   📚 Metrics discovered from deep research")
                else:
                    logger.info("   ℹ️  Using base metrics (research not available)")
                
                # Update workflow with discovered metrics
                if workflow and technique:
                    await workflow.initialize_workflow(
                        technique=technique,
                        user_requests=discovered_metrics
                    )
                    logger.info(f"✅ Workflow updated with discovered metrics")
                
                # Respond to user
                response = request_handler._format_discovery_response(discovery)
                
                # Add to transcript
                if workflow and hasattr(workflow, 'add_transcript_entry'):
                    workflow.add_transcript_entry("assistant", response)
                
                await agent.llm.simple_response(text=response)
                
                return True
                
            except Exception as e:
                logger.error(f"❌ Error in metric discovery: {e}", exc_info=True)
                return False
    
    return False


async def monitor_transcript(agent, workflow: AgenticMLWorkflow):
    """
    Monitor and capture transcript entries from agent/user interactions.
    Attempts to hook into vision-agents event system for automatic capture.
    Falls back to explicit tracking if events not available.
    """
    global request_handler
    
    await asyncio.sleep(5)  # Wait for initial setup
    
    # Note: Event handlers are set up in join_call() if available
    # This monitoring task is a fallback/placeholder
    # Actual capture happens via:
    # 1. Event handlers (if available)
    # 2. Explicit tracking in user_request_handler
    # 3. Explicit tracking when sending agent responses
    
    while True:
        try:
            await asyncio.sleep(1)  # Check frequently
            # Event handlers do the actual work
        except asyncio.CancelledError:
            logger.info("Transcript monitoring cancelled")
            break
        except Exception as e:
            logger.debug(f"Error in transcript monitoring: {e}")
            await asyncio.sleep(5)


async def save_call_outputs(
    workflow: AgenticMLWorkflow,
    activity: Optional[str],
    technique: Optional[str],
    call_id: Optional[str] = None
):
    """
    Save metrics JSON, overlay video, and transcript when stream call ends.
    
    Args:
        workflow: The workflow instance with stored data
        activity: Activity name (gymnastics, fitness, posture, yoga)
        technique: Technique name
        call_id: Call/Video ID for filename
    """
    try:
        logger.info("💾 Saving call outputs...")
        
        # Create output directory
        output_dir = Path("stream_output")
        output_dir.mkdir(exist_ok=True)
        
        # Get activity/technique from workflow if available (may have been updated during call)
        # Priority: workflow > function parameter > "unknown"
        if workflow:
            final_activity = (workflow.current_activity if hasattr(workflow, 'current_activity') and workflow.current_activity 
                            else activity or "unknown")
            final_technique = (workflow.current_technique if hasattr(workflow, 'current_technique') and workflow.current_technique 
                             else technique or "unknown")
        else:
            final_activity = activity or "unknown"
            final_technique = technique or "unknown"
        
        # Generate filename with call_id if available, otherwise timestamp
        if call_id:
            # Use call_id as primary identifier
            activity_str = final_activity or "unknown"
            technique_str = final_technique or "unknown"
            base_name = f"{activity_str}_{technique_str}_{call_id}"
        else:
            # Fallback to timestamp
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            activity_str = final_activity or "unknown"
            technique_str = final_technique or "unknown"
            base_name = f"{activity_str}_{technique_str}_{timestamp}"
        
        # 1. Save metrics JSON with insights
        metrics_data = {
            "activity": activity_str,
            "technique": technique_str,
            "timestamp": datetime.utcnow().isoformat(),
            "workflow_summary": workflow.get_workflow_summary(),
            "metrics": workflow.workflow_state.get("metrics", {}),
            "analysis": workflow.workflow_state.get("analysis", {}),
            "standards_comparison": workflow.workflow_state.get("analysis", {}).get("comparison", {}),
            "insights": _generate_insights(workflow),
            "user_requests": workflow.user_requests,
            "selected_models": workflow.workflow_state.get("selected_models", {}),
            "workflow_sequence": workflow.workflow_sequence,
            "completed_steps": len(workflow.completed_steps),
            "total_steps": len(workflow.workflow_sequence)
        }
        
        metrics_file = output_dir / f"{base_name}_metrics.json"
        with open(metrics_file, 'w') as f:
            json.dump(metrics_data, f, indent=2, default=str)
        
        logger.info(f"✅ Metrics JSON saved to: {metrics_file}")
        
        # 2. Save overlay video if frames are available
        frames = workflow.workflow_state.get("frames", [])
        if frames:
            video_file = output_dir / f"{base_name}_overlay.mp4"
            
            # Get video dimensions from first frame
            if frames and len(frames) > 0:
                first_frame = frames[0].get("frame")
                if first_frame is not None and isinstance(first_frame, np.ndarray):
                    height, width = first_frame.shape[:2]
                    fps = 30  # Default FPS
                    
                    # Try to get FPS from frame data
                    if frames[0].get("fps"):
                        fps = frames[0]["fps"]
                    
                    # Create video writer
                    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                    video_writer = cv2.VideoWriter(
                        str(video_file),
                        fourcc,
                        fps,
                        (width, height)
                    )
                    
                    # Write all frames
                    for frame_data in frames:
                        frame = frame_data.get("frame")
                        if frame is not None and isinstance(frame, np.ndarray):
                            video_writer.write(frame)
                    
                    video_writer.release()
                    logger.info(f"✅ Overlay video saved to: {video_file}")
                else:
                    logger.warning("⚠️  Frames not in correct format, skipping video save")
            else:
                logger.warning("⚠️  No valid frames to save")
        else:
            logger.info("ℹ️  No frames stored, skipping video save")
        
        # 3. Save transcript as text file
        transcript = workflow.transcript if hasattr(workflow, 'transcript') else workflow.workflow_state.get("transcript", [])
        if transcript:
            transcript_file = output_dir / f"{base_name}_transcript.txt"
            with open(transcript_file, 'w', encoding='utf-8') as f:
                f.write(f"Call Transcript\n")
                f.write(f"{'='*60}\n")
                f.write(f"Call ID: {call_id or 'N/A'}\n")
                f.write(f"Activity: {activity_str}\n")
                f.write(f"Technique: {technique_str}\n")
                f.write(f"Timestamp: {datetime.utcnow().isoformat()}\n")
                f.write(f"{'='*60}\n\n")
                
                for entry in transcript:
                    role = entry.get("role", "unknown")
                    content = entry.get("content", "")
                    timestamp = entry.get("timestamp", "")
                    
                    # Format entry
                    role_label = "USER" if role == "user" else "AGENT"
                    f.write(f"[{timestamp}] {role_label}:\n")
                    f.write(f"{content}\n")
                    f.write(f"\n{'-'*60}\n\n")
            
            logger.info(f"✅ Transcript saved to: {transcript_file}")
        else:
            logger.info("ℹ️  No transcript entries to save")
        
        logger.info(f"📁 All outputs saved to: {output_dir}/")
        
    except Exception as e:
        logger.error(f"❌ Error saving call outputs: {e}", exc_info=True)


def _generate_insights(workflow: AgenticMLWorkflow) -> Dict[str, Any]:
    """
    Generate insights from workflow metrics and analysis, including root causes and recommendations.
    
    Args:
        workflow: The workflow instance
    
    Returns:
        Dictionary with insights including root_causes and structured recommendations
    """
    insights = {
        "summary": "",
        "key_findings": [],
        "root_causes": [],
        "recommendations": [],
        "performance_score": None
    }
    
    try:
        metrics = workflow.workflow_state.get("metrics", {})
        analysis = workflow.workflow_state.get("analysis", {})
        comparison = analysis.get("comparison", {})
        
        # Generate summary
        technique_name = workflow.current_technique or "unknown technique"
        if metrics:
            metric_count = len(metrics)
            insights["summary"] = f"Analyzed {metric_count} metrics for {technique_name}"
        else:
            insights["summary"] = f"Analysis for {technique_name}"
        
        # Extract gaps for key findings
        gaps = comparison.get("gaps", [])
        if gaps:
            insights["key_findings"] = [
                {
                    "metric": gap.get("metric", "unknown"),
                    "current": gap.get("current_value"),
                    "target": gap.get("target_value"),
                    "gap": gap.get("gap"),
                    "status": "needs_improvement"
                }
                for gap in gaps[:10]  # Top 10 gaps
            ]
        
        # Extract root causes from LLM insights or generate from gaps
        llm_insights = comparison.get("llm_insights", {})
        root_causes_from_llm = llm_insights.get("root_causes", [])
        
        if root_causes_from_llm:
            # Use LLM-generated root causes
            insights["root_causes"] = [
                {
                    "metric": rc.get("metric", "unknown"),
                    "root_cause": rc.get("root_cause", ""),
                    "biomechanical_explanation": rc.get("biomechanical_explanation", ""),
                    "correlation_with_other_metrics": rc.get("correlation_with_other_metrics", "")
                }
                for rc in root_causes_from_llm[:10]  # Top 10 root causes
            ]
        elif gaps:
            # Generate root causes from gaps if LLM insights not available
            # Map common metrics to likely root causes
            root_cause_mapping = {
                "landing_knee_bend": "Insufficient knee extension during flight or early flexion before landing",
                "height_off_floor": "Insufficient drive from takeoff or improper technique execution",
                "knee_straightness": "Limited flexibility or muscle tightness preventing full extension",
                "impact_force": "Hard landing due to insufficient shock absorption or improper landing technique",
                "rotation": "Insufficient rotation due to timing issues or lack of momentum",
                "split_angle": "Limited hip flexibility preventing full split extension",
                "hip_alignment": "Weak core stability or improper technique causing misalignment",
                "shoulder_position": "Muscle imbalance or poor posture affecting shoulder alignment",
                "forward_head": "Weak neck muscles or poor ergonomic setup",
                "rounded_back": "Weak core muscles or poor spinal alignment",
            }
            
            insights["root_causes"] = []
            for gap in gaps[:10]:
                metric_name = gap.get("metric", "").lower()
                root_cause = "Biomechanical or technique issue requiring further analysis"
                
                # Find matching root cause from mapping
                for key, cause in root_cause_mapping.items():
                    if key in metric_name:
                        root_cause = cause
                        break
                
                insights["root_causes"].append({
                    "metric": gap.get("metric", "unknown"),
                    "root_cause": root_cause,
                    "current_value": gap.get("current_value"),
                    "target_value": gap.get("target_value"),
                    "gap": gap.get("gap")
                })
        
        # Extract and structure recommendations
        recommendations_from_llm = llm_insights.get("recommendations", [])
        
        if recommendations_from_llm:
            # Structure LLM recommendations
            insights["recommendations"] = [
                {
                    "priority": rec.get("priority", "medium"),
                    "metric": rec.get("metric", ""),
                    "what": rec.get("recommendation", ""),
                    "why": rec.get("reasoning", ""),
                    "how": rec.get("coaching_cue", ""),
                    "expected_impact": rec.get("expected_improvement", "")
                }
                for rec in recommendations_from_llm[:10]  # Top 10 recommendations
            ]
        elif comparison.get("recommendations"):
            # Use comparison recommendations if LLM recommendations not available
            recs = comparison["recommendations"]
            if isinstance(recs, list):
                # If it's a list of strings, structure them
                if recs and isinstance(recs[0], str):
                    insights["recommendations"] = [
                        {
                            "priority": "medium",
                            "what": rec,
                            "why": "",
                            "how": "",
                            "expected_impact": ""
                        }
                        for rec in recs[:10]
                    ]
                else:
                    # If already structured, use as-is
                    insights["recommendations"] = recs[:10]
        
        # Performance score (if available)
        if comparison.get("all_met") is not None:
            if comparison["all_met"]:
                insights["performance_score"] = 1.0
            else:
                # Calculate score based on gaps
                total_gaps = len(gaps)
                if total_gaps == 0:
                    insights["performance_score"] = 1.0
                elif total_gaps <= 2:
                    insights["performance_score"] = 0.8
                elif total_gaps <= 5:
                    insights["performance_score"] = 0.6
                else:
                    insights["performance_score"] = 0.4
        
        # Add historical feedback if available
        if comparison.get("feedback_with_history"):
            insights["historical_feedback"] = comparison["feedback_with_history"]
        
        # Add technique errors if available
        if llm_insights.get("technique_errors"):
            insights["technique_errors"] = llm_insights["technique_errors"]
        
    except Exception as e:
        logger.error(f"Error generating insights: {e}", exc_info=True)
    
    return insights


if __name__ == "__main__":
    if VISION_AGENTS_AVAILABLE:
        cli(AgentLauncher(create_agent=create_agent, join_call=join_call))
    else:
        logger.info("Running in standalone mode - use workflow directly")
        # Can run workflow without vision-agents for testing
        logger.info("To use with vision-agents, install: pip install vision-agents[getstream,openai,ultralytics,gemini]")







