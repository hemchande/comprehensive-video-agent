# Agent Activity & Technique Prompting

## Overview

The streaming agent now **actively asks the user** for both the **activity** and **technique** if not provided, ensuring proper context-aware analysis.

## Supported Activities

1. **Gymnastics**: Back handsprings, flips, vaults, bars, beam, floor routines
2. **Fitness**: Squats, deadlifts, push-ups, pull-ups, cardio exercises
3. **Posture**: Standing, sitting, ergonomic analysis, spinal alignment
4. **Yoga**: Asanas, poses, alignment, breath awareness

## Agent Behavior

### When Activity/Technique Not Provided

The agent will greet the user with:

```
Hello! I'm your CV ML Agent for Multi-Activity Analytics with Deep Research capabilities.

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
```

### When Activity/Technique Provided

The agent will show an activity-specific greeting with:
- Current activity and technique
- Activity-specific base metrics
- Activity-specific examples

## Activity-Specific Base Metrics

### Gymnastics
- Height off floor
- Impact force
- Landing bend angles
- Knee straightness

### Fitness
- Range of motion
- Tempo control
- Spinal alignment
- Joint alignment

### Posture
- Rounded back
- Arched back
- Hunched shoulders
- Forward head posture
- Hyperextended knees
- Bowed knees
- Hip alignment

### Yoga
- Joint stacking
- Spinal alignment
- Foundation stability
- Breath awareness

## Implementation Details

### Agent Instructions

The agent instructions now include:
- Multi-activity support documentation
- Activity-specific metric lists
- Instructions to ask for activity/technique if not provided
- Activity-aware metric discovery

### Greeting Logic

```python
if not selected_activity or not selected_technique:
    # Show prompt asking for activity and technique
else:
    # Show activity-specific greeting
```

### Metric Discovery

Activity is now passed to metric discovery:

```python
discovery = metric_discovery.discover_metrics_from_request(
    user_text=user_request,
    technique=technique,
    activity=detected_activity  # ✅ Now included
)
```

### Workflow Initialization

Activity context is logged and used:

```python
await workflow.initialize_workflow(
    technique=selected_technique,
    user_requests=user_requests
)
logger.info(f"✅ Workflow initialized for activity: {selected_activity}, technique: {selected_technique}")
```

## User Flow

1. **User joins call** → Agent greets
2. **If activity/technique not provided** → Agent asks:
   - "What activity are you focusing on?"
   - "What specific technique or exercise are you performing?"
3. **User responds** → Agent:
   - Detects activity and technique from response
   - Uses activity-specific base metrics
   - Initializes workflow with activity context
4. **User requests metrics** → Agent:
   - Uses activity context for metric discovery
   - Compares to activity-specific standards
   - Provides activity-aware analysis

## Examples

### Example 1: User Provides Activity & Technique

**User**: "I want to analyze my gymnastics back handspring"

**Agent**: 
- Detects: activity="gymnastics", technique="back handspring"
- Uses gymnastics base metrics
- Compares to FIG standards

### Example 2: User Doesn't Provide Activity

**Agent**: "What activity are you focusing on? (gymnastics, fitness, posture, or yoga)"

**User**: "gymnastics"

**Agent**: "What specific technique or exercise are you performing?"

**User**: "back handspring"

**Agent**: Proceeds with gymnastics analysis

### Example 3: Activity-Specific Request

**User**: "Check my sitting posture"

**Agent**:
- Detects: activity="posture", technique="sitting posture"
- Uses posture base metrics (rounded back, hunched shoulders, forward head, etc.)
- Compares to biomechanical standards

## Benefits

1. **Context-Aware**: Agent knows which activity user is focusing on
2. **Proper Metrics**: Uses activity-specific base metrics automatically
3. **Better Standards**: Compares to activity-specific standards (FIG, biomechanical, yoga, etc.)
4. **User-Friendly**: Prompts user if information missing
5. **Flexible**: Can detect from user text or ask explicitly

## Summary

✅ Agent now **asks for activity and technique** if not provided
✅ Uses **activity-specific base metrics** automatically
✅ Passes **activity context** to metric discovery and workflow
✅ Provides **activity-specific greetings** and examples
✅ **Multi-activity support** fully integrated

The agent is now fully context-aware and will ensure it has the necessary information (activity and technique) before proceeding with analysis!





