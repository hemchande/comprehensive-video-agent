# Posture Base Metrics

## Overview

The posture activity now has **7 base metrics** that are automatically tracked for all posture analyses:

1. **Rounded Back** (Kyphosis)
2. **Arched Back** (Hyperlordosis)
3. **Hunched Shoulders**
4. **Forward Head Posture** (Distended Neck)
5. **Hyperextended Knees**
6. **Bowed Knees** (Varus/Valgus)
7. **Hip Alignment**

## Base Metrics Details

### 1. Rounded Back (Kyphosis)

**Detection:**
- Measures forward curve of upper spine
- Calculates angle between shoulder-hip line and vertical
- Detects when shoulders are forward relative to hips

**Metrics:**
- `rounded_back_angle` - Forward curve angle (degrees)
- `rounded_back_detected` - Binary flag (0/1)
- `shoulder_forward_position_cm` - Shoulder forward distance

**Thresholds:**
- **Ideal**: 0° (no rounding)
- **Acceptable**: <5°
- **Poor**: >10° (rounded back detected)

### 2. Arched Back (Hyperlordosis)

**Detection:**
- Measures excessive lumbar curve
- Calculates hip forward position relative to shoulders
- Detects when hips are pushed forward

**Metrics:**
- `arched_back_angle` - Lumbar arch angle (degrees)
- `arched_back_detected` - Binary flag (0/1)
- `lumbar_arch_cm` - Lumbar arch distance

**Thresholds:**
- **Ideal**: 0° (natural curve)
- **Acceptable**: <10°
- **Poor**: >15° (arched back detected)

### 3. Hunched Shoulders

**Detection:**
- Measures forward shoulder position
- Calculates distance shoulders are forward relative to hips
- Detects rounded/forward shoulder posture

**Metrics:**
- `shoulder_forward_position_cm` - Forward distance (cm)
- `hunched_shoulders_detected` - Binary flag (0/1)
- `hunched_shoulders_angle` - Forward angle (degrees)

**Thresholds:**
- **Ideal**: <2cm forward
- **Acceptable**: 2-2.5cm
- **Poor**: >2.5cm (hunched shoulders detected)

### 4. Forward Head Posture (Distended Neck)

**Detection:**
- Measures head forward position relative to shoulders
- Calculates distance head is forward from ideal alignment
- Detects cervical strain risk

**Metrics:**
- `forward_head_posture_cm` - Forward distance (cm)
- `forward_head_detected` - Binary flag (0/1)
- `forward_head_angle` - Forward angle (degrees)

**Thresholds:**
- **Ideal**: <2.5cm forward
- **Acceptable**: 2.5-4cm
- **Poor**: >4cm (forward head detected)

### 5. Hyperextended Knees

**Detection:**
- Measures knee extension beyond 180°
- Calculates knee angle from hip-knee-ankle
- Detects locked/hyperextended knees

**Metrics:**
- `left_knee_hyperextension_angle` - Hyperextension angle (degrees)
- `right_knee_hyperextension_angle` - Hyperextension angle (degrees)
- `left_knee_hyperextended` - Binary flag (0/1)
- `right_knee_hyperextended` - Binary flag (0/1)
- `knee_hyperextended_avg` - Average hyperextension

**Thresholds:**
- **Ideal**: 175-180° (straight, not hyperextended)
- **Acceptable**: 180-185°
- **Poor**: >185° (hyperextended, locked knees)

### 6. Bowed Knees (Varus/Valgus)

**Detection:**
- Measures knee alignment deviation
- Calculates valgus (knock-knee) and varus (bow-leg) angles
- Detects knee misalignment

**Metrics:**
- `left_knee_valgus_angle` - Valgus angle (degrees)
- `right_knee_valgus_angle` - Valgus angle (degrees)
- `left_knee_varus_angle` - Varus angle (degrees)
- `right_knee_varus_angle` - Varus angle (degrees)
- `left_knee_bowed_detected` - Binary flag (0/1)
- `right_knee_bowed_detected` - Binary flag (0/1)
- `knee_bowed_avg` - Average bowing

**Thresholds:**
- **Ideal**: <5° deviation (aligned)
- **Acceptable**: 5-10°
- **Poor**: >10° (bowed knees detected)

### 7. Hip Alignment

**Detection:**
- Measures hip levelness and alignment
- Calculates vertical difference between left/right hips
- Detects hip tilt and misalignment

**Metrics:**
- `hip_tilt_pixels` - Vertical difference (pixels)
- `hip_tilt_cm` - Vertical difference (cm)
- `hip_alignment_angle` - Alignment angle (degrees)
- `hip_misaligned` - Binary flag (0/1)
- `hip_width_pixels` - Horizontal distance
- `hip_center_x`, `hip_center_y` - Center position

**Thresholds:**
- **Ideal**: <5° difference (level)
- **Acceptable**: <10°
- **Poor**: >15° (hip misaligned)

## Posture Score

**Overall Posture Assessment:**
- `posture_issues_count` - Number of issues detected (0-9)
- `posture_score` - Overall score (0-1, higher = better)
  - Calculation: `1.0 - (0.1 × number of issues)`
  - **Ideal**: 1.0 (no issues)
  - **Acceptable**: >0.8 (1-2 minor issues)
  - **Poor**: <0.7 (3+ issues)

## Usage

### Automatic Detection

When user requests posture analysis:
```python
discovery = metric_discovery.discover_metrics_from_request(
    user_text="Analyze my sitting posture",
    technique="posture_ergonomic_sitting",
    activity="posture"
)

# Returns base metrics:
# - rounded back
# - arched back
# - hunched shoulders
# - forward head posture
# - hyperextended knees
# - bowed knees
# - hip alignment
```

### Metric Calculation

```python
metrics = technique_metrics.calculate_metrics(
    keypoints=keypoints,
    technique="posture_ergonomic_sitting",
    user_requests=["rounded back", "hunched shoulders", "forward head posture"]
)

# Calculates all posture base metrics automatically
# Returns 30+ posture-specific metrics
```

## Example Output

```
Posture Issues Detected:
  ❌ Rounded Back: 12.5°
  ❌ Hunched Shoulders: 3.2cm
  ❌ Forward Head: 4.5cm
  ✅ Arched Back: 0.0° (OK)
  ✅ Hyperextended Knees: 0.0° (OK)
  ✅ Bowed Knees: 0.0° (OK)
  ✅ Hip Alignment: 0.5cm (OK)

Posture Score: 0.70 (3 issues detected)
```

## Integration

These base metrics are:
- ✅ **Always calculated** for posture activity
- ✅ **Automatically included** in metric discovery
- ✅ **Derived from joint information** (no external sensors needed)
- ✅ **Real-time tracking** during video stream
- ✅ **Comprehensive coverage** of major postural issues

## Benefits

1. **Comprehensive**: Covers all major postural issues
2. **Automatic**: No need to specify each metric
3. **Quantitative**: Provides exact measurements
4. **Health-Focused**: Addresses injury risk factors
5. **Actionable**: Clear thresholds for improvement





