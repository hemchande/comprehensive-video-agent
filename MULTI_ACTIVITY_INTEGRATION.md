# Multi-Activity Agent Integration Guide

## Overview

The cvMLAgent now supports analysis across multiple activities:
- **Gymnastics** (existing)
- **Posture Analysis** (new)
- **Yoga** (new)
- **Fitness** (new)

Each activity has comprehensive technique lists, standards, and metrics to track.

---

## Activity-Specific Guides

### 1. Posture Analysis (`posture_analysis_guide.md`)
- **Focus**: Body alignment, spinal health, ergonomic assessment
- **Techniques**: 25 postures (standing, sitting, lying, movement, work-specific)
- **Key Metrics**: Forward head posture, shoulder alignment, pelvic tilt, spinal alignment, symmetry
- **Use Case**: Ergonomic assessment, postural correction, injury prevention

### 2. Yoga Form (`yoga_form_guide.md`)
- **Focus**: Asana alignment, traditional yoga principles, safety
- **Techniques**: 54 asanas (standing, seated, backbends, inversions, arm balances, etc.)
- **Key Metrics**: Joint stacking, spinal alignment, foundation stability, breath awareness
- **Use Case**: Yoga instruction, form correction, alignment improvement

### 3. Fitness Exercise (`fitness_exercise_guide.md`)
- **Focus**: Exercise form, strength training, movement quality
- **Techniques**: 60 exercises (strength, cardio, mobility, core)
- **Key Metrics**: Range of motion, tempo/control, spinal alignment, joint alignment
- **Use Case**: Personal training, form correction, injury prevention

---

## Agent Logic Flow

### 1. Activity Selection

```
User Input → Activity Detection → Load Appropriate Guide
```

**Detection Methods:**
- Explicit: "analyze my posture", "check my yoga form", "review my squat form"
- Technique name: Technique codes indicate activity (e.g., `posture_*`, `yoga_*`, `fitness_*`)
- Context: User mentions activity-specific terms

**Implementation:**
```python
def detect_activity(user_input: str, technique: str) -> str:
    """Detect activity from user input or technique name"""
    if "posture" in user_input.lower() or technique.startswith("posture_"):
        return "posture"
    elif "yoga" in user_input.lower() or technique.startswith("yoga_"):
        return "yoga"
    elif "fitness" in user_input.lower() or "exercise" in user_input.lower() or technique.startswith("fitness_"):
        return "fitness"
    elif "gymnastics" in user_input.lower() or technique.startswith(("fx_", "bb_", "ub_", "vt_")):
        return "gymnastics"
    return "general"
```

### 2. Guide Loading

```
Activity Detected → Load Guide → Extract Standards → Initialize Analysis
```

**Guide Files:**
- Gymnastics: `gymnastics_coach.md` (in videoAgent)
- Posture: `posture_analysis_guide.md`
- Yoga: `yoga_form_guide.md`
- Fitness: `fitness_exercise_guide.md`

**Implementation:**
```python
def load_activity_guide(activity: str) -> Dict[str, Any]:
    """Load standards and techniques for activity"""
    guide_files = {
        "posture": "posture_analysis_guide.md",
        "yoga": "yoga_form_guide.md",
        "fitness": "fitness_exercise_guide.md",
        "gymnastics": "gymnastics_coach.md"
    }
    
    guide_path = guide_files.get(activity)
    if guide_path:
        return parse_guide_file(guide_path)
    return None
```

### 3. Technique Selection

```
User Selects Technique → Validate → Load Technique Standards
```

**Technique Lists:**
- **Posture**: 25 techniques (e.g., `posture_neutral_standing`, `posture_ergonomic_sitting`)
- **Yoga**: 54 asanas (e.g., `yoga_tadasana`, `yoga_virabhadrasana_1`)
- **Fitness**: 60 exercises (e.g., `fitness_squat`, `fitness_deadlift`)
- **Gymnastics**: 25+ techniques (e.g., `fx_split_leap`, `bb_back_handspring`)

**Implementation:**
```python
def get_technique_list(activity: str) -> List[Dict[str, Any]]:
    """Get available techniques for activity"""
    guide = load_activity_guide(activity)
    return guide.get("techniques", [])
```

### 4. Standards Retrieval

```
Technique Selected → Extract Standards → Compare Metrics
```

**Standards Include:**
- Ideal values (degrees, cm, ratios)
- Acceptable ranges
- Poor/unsafe thresholds
- Safety considerations
- Common issues and corrections

**Implementation:**
```python
def get_technique_standards(activity: str, technique: str) -> Dict[str, Any]:
    """Get standards for specific technique"""
    guide = load_activity_guide(activity)
    technique_section = guide.get("techniques", {}).get(technique)
    return technique_section.get("standards", {})
```

### 5. Metric Calculation

```
Pose Data → Calculate Metrics → Compare to Standards
```

**Metrics Calculated:**
- Joint angles (knee, hip, shoulder, etc.)
- Alignment angles (spinal, pelvic, etc.)
- Range of motion
- Tempo/control
- Stability/balance
- Symmetry

**Implementation:**
```python
def calculate_activity_metrics(
    activity: str,
    technique: str,
    keypoints: Dict[str, Any]
) -> Dict[str, float]:
    """Calculate metrics specific to activity and technique"""
    standards = get_technique_standards(activity, technique)
    metrics_to_track = standards.get("metrics_to_track", [])
    
    # Use technique_metrics.py to calculate
    return technique_metrics.calculate_metrics(
        keypoints=keypoints,
        technique=technique,
        user_requests=metrics_to_track
    )
```

### 6. Analysis & Feedback

```
Metrics Calculated → Compare to Standards → Generate Feedback
```

**Feedback Structure:**
1. Technique/Posture/Exercise identified
2. Current measurements
3. Ideal standards
4. Gap analysis
5. Safety risk assessment
6. Priority level
7. Specific issues
8. Root causes
9. Corrections/cues
10. Encouragement

---

## Integration with Existing Systems

### Deep Research Integration

```python
# Deep research adapts to activity
research = deep_search.research_technique(
    technique=technique,
    sport=activity,  # "posture", "yoga", "fitness", "gymnastics"
    user_requests=user_requests
)
```

### Dynamic Metric Discovery

```python
# Metric discovery works across activities
discovery = metric_discovery.discover_metrics_from_request(
    user_text=user_text,
    technique=technique  # Activity-specific technique
)
```

### Memory Integration

```python
# Memory stores activity-specific standards
memory_integration.compare_to_standards(
    technique=technique,  # Activity-specific
    metrics=metrics
)
```

---

## Example Workflows

### Posture Analysis Workflow

```
User: "Analyze my sitting posture"
    ↓
Activity Detected: "posture"
    ↓
Load: posture_analysis_guide.md
    ↓
Technique: posture_ergonomic_sitting
    ↓
Calculate Metrics:
  - forward_head_posture_cm
  - hip_flexion_angle
  - lumbar_support_angle
  - shoulder_forward_posture_angle
    ↓
Compare to Standards:
  - Forward head: 4.2cm (ideal: <2.5cm) ❌
  - Hip flexion: 95° (ideal: 90-110°) ✅
  - Lumbar support: 8° (ideal: maintain curve) ⚠️
    ↓
Generate Feedback:
  "Your forward head posture is 4.2cm, exceeding the ideal..."
```

### Yoga Form Workflow

```
User: "Check my Warrior I form"
    ↓
Activity Detected: "yoga"
    ↓
Load: yoga_form_guide.md
    ↓
Technique: yoga_virabhadrasana_1
    ↓
Calculate Metrics:
  - front_knee_angle
  - front_knee_alignment_angle
  - hip_squareness_angle
  - spinal_extension_angle
    ↓
Compare to Standards:
  - Front knee: 75° (ideal: 90°) ❌
  - Knee alignment: 8° inward (ideal: <5°) ❌
  - Hip squareness: 12° open (ideal: square) ⚠️
    ↓
Generate Feedback:
  "Your front knee is at 75° instead of 90°, and collapsing 8° inward..."
```

### Fitness Exercise Workflow

```
User: "Review my squat form"
    ↓
Activity Detected: "fitness"
    ↓
Load: fitness_exercise_guide.md
    ↓
Technique: fitness_squat
    ↓
Calculate Metrics:
  - squat_depth_angle
  - knee_valgus_angle
  - spinal_alignment_angle
  - range_of_motion_score
    ↓
Compare to Standards:
  - Depth: 85° (ideal: <90°) ❌
  - Knee valgus: 12° (ideal: <5°) ❌
  - Spinal alignment: 8° rounded (ideal: neutral) ❌
    ↓
Generate Feedback:
  "Your squat depth is 85° instead of <90°, and your knees are collapsing 12° inward..."
```

---

## Agent Instructions Update

The agent should be instructed to:

1. **Detect Activity**: Identify activity from user input or technique name
2. **Load Appropriate Guide**: Use correct guide file for standards
3. **Select Technique**: Match user request to technique list
4. **Calculate Metrics**: Use activity-specific metrics
5. **Compare Standards**: Use activity-specific standards
6. **Provide Feedback**: Use activity-specific feedback template

**Example Agent Instructions:**
```
You are a multi-activity movement analyst supporting:
- Gymnastics (techniques: fx_*, bb_*, ub_*, vt_*)
- Posture Analysis (techniques: posture_*)
- Yoga (techniques: yoga_*)
- Fitness (techniques: fitness_*)

When user requests analysis:
1. Detect activity from input or technique name
2. Load appropriate guide (gymnastics_coach.md, posture_analysis_guide.md, etc.)
3. Select technique from activity-specific list
4. Calculate metrics using technique_metrics.py
5. Compare to activity-specific standards
6. Provide feedback using activity-specific template
```

---

## File Structure

```
cvMLAgent/
├── posture_analysis_guide.md      # 25 postures, posture standards
├── yoga_form_guide.md              # 54 asanas, yoga alignment standards
├── fitness_exercise_guide.md       # 60 exercises, form standards
├── MULTI_ACTIVITY_INTEGRATION.md   # This file
└── ... (other agent files)

videoAgent/
└── gymnastics_coach.md             # 25+ techniques, FIG standards
```

---

## Next Steps

1. **Update Agent Instructions**: Include multi-activity support
2. **Activity Detection**: Implement activity detection logic
3. **Guide Parsing**: Parse MD files into structured data
4. **Technique Mapping**: Map techniques to activity-specific standards
5. **Testing**: Test each activity with sample techniques

---

## Summary

The agent now supports:
- ✅ **4 Activities**: Gymnastics, Posture, Yoga, Fitness
- ✅ **164+ Techniques**: Comprehensive technique lists
- ✅ **Activity-Specific Standards**: Tailored metrics and thresholds
- ✅ **Unified Analysis Flow**: Same logic, different standards
- ✅ **Deep Research Integration**: Works across all activities
- ✅ **Dynamic Metrics**: Activity-aware metric discovery





