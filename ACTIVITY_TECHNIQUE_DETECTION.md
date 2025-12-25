# Activity and Technique Detection from User Requests

## Overview

The system now automatically detects both **activity/sport** and **technique** from user requests, ensuring deep research and metric discovery use the correct context.

## Detection Flow

```
User Request
    ↓
Parse Request
    ├─→ Detect Activity (gymnastics, yoga, fitness, posture)
    ├─→ Detect Technique (back handspring, Warrior I, squat, etc.)
    ├─→ Extract Track Requests ("track height", "monitor alignment")
    └─→ Extract Improve Requests ("improve landing", "fix knee")
    ↓
Deep Research (with activity + technique)
    ↓
Metric Discovery (with activity + technique context)
    ↓
Metric Calculation
```

## Activity Detection

### Keywords by Activity

**Gymnastics:**
- Keywords: "gymnastics", "gymnast", "gymnastic", "floor", "beam", "bars", "vault"
- Technique prefixes: `fx_`, `bb_`, `ub_`, `vt_`

**Yoga:**
- Keywords: "yoga", "yogi", "asana", "pose", "yoga pose"
- Technique prefixes: `yoga_`

**Fitness:**
- Keywords: "fitness", "exercise", "workout", "training", "strength", "cardio"
- Technique prefixes: `fitness_`

**Posture:**
- Keywords: "posture", "postural", "sitting", "standing", "ergonomic", "alignment"
- Technique prefixes: `posture_`

### Detection Examples

```
"I want to analyze my gymnastics back handspring"
  → Activity: gymnastics
  → Technique: back handspring

"I want to check my yoga Warrior I pose"
  → Activity: yoga
  → Technique: warrior i

"Check my fitness squat form"
  → Activity: fitness
  → Technique: squat

"Analyze my sitting posture"
  → Activity: posture
  → Technique: sitting
```

## Technique Detection

### Technique Patterns

**Gymnastics:**
- "back handspring", "front handspring", "back tuck", "split leap"
- `bb_back_handspring`, `fx_split_leap`, etc.

**Yoga:**
- "warrior i", "warrior ii", "mountain pose", "tree pose", "downward dog"
- `yoga_virabhadrasana_1`, `yoga_tadasana`, etc.

**Fitness:**
- "squat", "deadlift", "bench press", "overhead press", "pull-up"
- `fitness_squat`, `fitness_deadlift`, etc.

**Posture:**
- "sitting", "standing", "lying"
- `posture_ergonomic_sitting`, `posture_neutral_standing`, etc.

## Complete Flow Examples

### Example 1: Gymnastics with Activity + Technique

**User Query:**
```
"I want to analyze my gymnastics back handspring and track height and improve my landing technique"
```

**Detection:**
- Activity: `gymnastics` (from "gymnastics")
- Technique: `back handspring` (from "back handspring")
- Track: `["height"]`
- Improve: `["my landing technique"]`

**Deep Research:**
- Queries: "gymnastics back handspring proper technique standards"
- Activity context: `gymnastics`
- Technique context: `back handspring`

**Metric Discovery:**
- Uses activity: `gymnastics`
- Uses technique: `back handspring`
- Combines with research findings

**Result:**
- 9 metrics discovered
- From deep research: True
- Activity-specific research

### Example 2: Yoga with Activity + Technique

**User Query:**
```
"I want to analyze my yoga Warrior I pose and check my hip alignment and shoulder position"
```

**Detection:**
- Activity: `yoga` (from "yoga")
- Technique: `warrior i` (from "Warrior I pose")
- Track: `[]`
- Improve: `["my hip alignment", "shoulder position"]`

**Deep Research:**
- Queries: "yoga warrior i proper technique standards"
- Activity context: `yoga`
- Technique context: `warrior i`

**Metric Discovery:**
- Uses activity: `yoga`
- Uses technique: `warrior i`
- Yoga-specific metrics

**Result:**
- Metrics discovered with yoga context
- Research focused on yoga alignment

### Example 3: Fitness with Activity + Technique

**User Query:**
```
"Check my fitness squat form and improve my depth and fix knee alignment"
```

**Detection:**
- Activity: `fitness` (from "fitness")
- Technique: `squat` (from "squat")
- Track: `[]`
- Improve: `["my depth", "knee alignment"]`

**Deep Research:**
- Queries: "fitness squat proper technique standards"
- Activity context: `fitness`
- Technique context: `squat`

**Metric Discovery:**
- Uses activity: `fitness`
- Uses technique: `squat`
- Fitness-specific metrics

**Result:**
- 8 metrics discovered
- From deep research: True
- Fitness form analysis

## Implementation

### Updated Methods

**`discover_metrics_from_request()`:**
```python
def discover_metrics_from_request(
    self,
    user_text: str,
    technique: Optional[str] = None,
    activity: Optional[str] = None  # NEW: Activity parameter
) -> Dict[str, Any]:
    # Detects activity and technique from user_text if not provided
    # Uses both in deep research
```

**`_parse_user_request()`:**
```python
def _parse_user_request(self, user_text: str) -> Dict[str, List[str]]:
    # Returns:
    # {
    #   "track": [...],
    #   "improve": [...],
    #   "technique": "back handspring",
    #   "activity": "gymnastics"  # NEW: Activity detection
    # }
```

**`_detect_activity_from_text()`:**
```python
def _detect_activity_from_text(
    self,
    user_text: str,
    technique: Optional[str] = None
) -> str:
    # Detects activity from:
    # 1. Keywords in user text
    # 2. Technique name prefix
    # 3. Defaults to "gymnastics" if unclear
```

## Test Results

### Test 1: Gymnastics
```
Query: "I want to analyze my gymnastics back handspring and track height and improve my landing technique"

Detected:
  ✅ Activity: gymnastics
  ✅ Technique: back handspring
  ✅ Track: ["height"]
  ✅ Improve: ["my landing technique"]

Deep Research:
  ✅ Queries: "gymnastics back handspring proper technique standards"
  ✅ Results: 15
  ✅ Metrics: 5

Metric Discovery:
  ✅ 9 metrics discovered
  ✅ From research: True
```

### Test 2: Yoga
```
Query: "I want to analyze my yoga Warrior I pose and check my hip alignment and shoulder position"

Detected:
  ✅ Activity: yoga
  ✅ Technique: warrior i
  ✅ Track: []
  ✅ Improve: ["my hip alignment", "shoulder position"]

Deep Research:
  ✅ Queries: "yoga warrior i proper technique standards"
  ✅ Results: 15
  ✅ Metrics: 4

Metric Discovery:
  ✅ Metrics discovered with yoga context
```

### Test 3: Fitness
```
Query: "Check my fitness squat form and improve my depth and fix knee alignment"

Detected:
  ✅ Activity: fitness
  ✅ Technique: squat
  ✅ Track: []
  ✅ Improve: ["my depth", "knee alignment"]

Deep Research:
  ✅ Queries: "fitness squat proper technique standards"
  ✅ Results: 15
  ✅ Metrics: 4

Metric Discovery:
  ✅ 8 metrics discovered
  ✅ From research: True
```

## Benefits

1. **Automatic Detection**: No need to specify activity/technique separately
2. **Context-Aware Research**: Deep research uses correct activity context
3. **Activity-Specific Metrics**: Metric discovery adapts to activity
4. **Better Queries**: Research queries include activity and technique
5. **Unified Flow**: Same flow works across all activities

## Usage

### In Test Script
```bash
# Activity and technique detected from query
python test_complete_flow.py \
  --query "I want to analyze my gymnastics back handspring and track height"

# Or specify explicitly
python test_complete_flow.py \
  --query "track height and improve landing" \
  --technique "bb_back_handspring" \
  --activity "gymnastics"
```

### In Agent
```python
# User says: "I want to analyze my yoga Warrior I pose"
discovery = metric_discovery.discover_metrics_from_request(
    user_text="I want to analyze my yoga Warrior I pose"
    # Activity and technique auto-detected!
)
```

## Summary

✅ **Activity Detection**: Automatically detects from user query or technique prefix
✅ **Technique Detection**: Extracts technique name from user query
✅ **Deep Research**: Uses both activity and technique for context
✅ **Metric Discovery**: Adapts to activity-specific needs
✅ **Unified Flow**: Works seamlessly across all activities

The system now fully supports activity and technique detection from user requests, ensuring deep research and metric discovery use the correct context!





