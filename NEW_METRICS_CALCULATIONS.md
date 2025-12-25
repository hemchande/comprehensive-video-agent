# New Metrics Calculations

## Overview

Added comprehensive metric calculations for all discovered metrics from deep research. The system now dynamically handles any metric request based on joint information.

## Newly Added Metrics

### 1. Hip Metrics (`_calculate_hip_metrics`)

**Metrics Calculated:**
- `hip_angle_left` / `hip_angle_right` - Hip flexion angle
- `hip_extension_left` / `hip_extension_right` - Hip extension (180° - flexion)
- `hip_angle_avg` - Average hip angle
- `hip_extension_avg` - Average hip extension
- `hip_tilt_pixels` - Vertical difference between hips (alignment)
- `hip_width_pixels` - Horizontal distance between hips
- `hip_center_x` / `hip_center_y` - Center position of hips
- `body_alignment_angle` - Body alignment deviation from vertical

**Calculation Method:**
- Uses joint angle calculation between shoulder-hip-knee
- Measures hip tilt from vertical alignment
- Calculates body alignment from shoulder-hip line

### 2. Shoulder Metrics (`_calculate_shoulder_metrics`)

**Metrics Calculated:**
- `shoulder_angle_left` / `shoulder_angle_right` - Shoulder joint angle
- `shoulder_angle_avg` - Average shoulder angle
- `shoulder_tilt_pixels` - Vertical difference between shoulders
- `shoulder_width_pixels` - Horizontal distance between shoulders
- `shoulder_center_x` / `shoulder_center_y` - Center position of shoulders
- `shoulder_elevation_left` / `shoulder_elevation_right` - Arm elevation relative to shoulder

**Calculation Method:**
- Uses joint angle calculation between elbow-shoulder-shoulder
- Measures shoulder alignment and tilt
- Calculates arm elevation for technique analysis

### 3. Extension Angles (`_calculate_extension_angles`)

**Metrics Calculated:**
- `knee_extension_left` / `knee_extension_right` - Knee extension (180° - bend)
- `elbow_extension_left` / `elbow_extension_right` - Elbow extension
- `hip_extension_left` / `hip_extension_right` - Hip extension
- `ankle_extension_left` / `ankle_extension_right` - Ankle extension (dorsiflexion)

**Calculation Method:**
- Extension = 180° - flexion angle
- Calculates for all major joints
- Useful for technique evaluation (straightness, form)

### 4. Flight Metrics (`_calculate_flight_metrics`)

**Metrics Calculated:**
- `in_flight` - Binary flag (1.0 = in flight, 0.0 = on ground)
- `flight_phase` - Flight phase indicator
- `vertical_displacement_pixels` - Vertical movement during flight
- `flight_height_pixels` - Current height during flight
- `flight_time_delta_s` - Time delta during flight phase

**Calculation Method:**
- Detects flight when ankles move upward
- Tracks vertical displacement
- Calculates time in flight (requires frame-by-frame tracking)

**Note:** Full flight time calculation requires persistent state across frames. Current implementation provides per-frame flight detection.

### 5. All Joint Angles (`_calculate_all_joint_angles`)

**Metrics Calculated:**
- `knee_angle_left` / `knee_angle_right`
- `hip_angle_left` / `hip_angle_right`
- `elbow_angle_left` / `elbow_angle_right`
- `shoulder_angle_left` / `shoulder_angle_right`
- `ankle_angle_left` / `ankle_angle_right`

**Calculation Method:**
- Comprehensive joint angle calculation for all major joints
- Uses standard joint angle formula (3-point angle)
- Provides complete biomechanical analysis

## Dynamic Metric Handling

The system now automatically handles any metric request:

```python
# Example: User requests discovered metrics
user_requests = [
    "height off floor",
    "hip alignment",
    "shoulder angles",
    "extension",
    "flight time"
]

# System automatically calculates:
# - Height (existing)
# - Hip metrics (new)
# - Shoulder metrics (new)
# - Extension angles (new)
# - Flight metrics (new)
```

## Integration with Discovered Metrics

When deep research discovers metrics like:
- `velocity` → Uses existing `_calculate_joint_kinematics`
- `force` → Uses existing `_calculate_impact_force`
- `hip` → Uses new `_calculate_hip_metrics`
- `shoulder` → Uses new `_calculate_shoulder_metrics`
- `extension` → Uses new `_calculate_extension_angles`
- `flight` → Uses new `_calculate_flight_metrics`
- `angle` → Uses new `_calculate_all_joint_angles`

## Metric Calculation Flow

```
User Request → Deep Research → Discovered Metrics
                                    ↓
                            Metric Calculation
                                    ↓
                    ┌───────────────┴───────────────┐
                    ↓                               ↓
            Existing Metrics              New Metrics
            (height, impact, etc.)       (hip, shoulder, etc.)
                    ↓                               ↓
                    └───────────────┬───────────────┘
                                    ↓
                            Complete Metrics Dict
```

## Example Usage

```python
from technique_metrics import TechniqueSupervisedMetrics

metrics_calc = TechniqueSupervisedMetrics(memory_integration)

# Calculate metrics for discovered list
keypoints = {...}  # Pose keypoints
user_requests = [
    "height off floor",
    "hip",
    "shoulder",
    "extension",
    "flight",
    "angle"
]

metrics = metrics_calc.calculate_metrics(
    keypoints=keypoints,
    technique="bb_back_handspring",
    user_requests=user_requests,
    frame_timestamp=0.033  # 30fps
)

# Metrics now include:
# - height_off_floor_m
# - hip_angle_left, hip_angle_right, hip_tilt_pixels, etc.
# - shoulder_angle_left, shoulder_angle_right, etc.
# - knee_extension_left, elbow_extension_left, etc.
# - in_flight, flight_height_pixels, etc.
# - All joint angles
```

## Notes

1. **Flight Time**: Full flight time calculation requires tracking across multiple frames. Current implementation provides per-frame detection. For full flight time, use frame-by-frame tracking in the workflow.

2. **Joint Angle Calculation**: All angles use the standard 3-point angle calculation:
   ```
   angle = arccos((a·b) / (|a| * |b|))
   ```
   Where `a` and `b` are vectors from the joint point.

3. **Dynamic Handling**: The system automatically detects metric keywords in user requests and calculates corresponding metrics. No manual mapping needed.

4. **Performance**: All calculations are optimized for real-time video processing. Joint angle calculations are O(1) per joint.

## Testing

Test new metrics:

```python
# Test hip metrics
metrics = calc._calculate_hip_metrics(keypoints)
assert "hip_angle_left" in metrics
assert "hip_tilt_pixels" in metrics

# Test shoulder metrics
metrics = calc._calculate_shoulder_metrics(keypoints)
assert "shoulder_angle_left" in metrics
assert "shoulder_tilt_pixels" in metrics

# Test extension angles
metrics = calc._calculate_extension_angles(keypoints)
assert "knee_extension_left" in metrics
assert "elbow_extension_left" in metrics

# Test flight metrics
metrics = calc._calculate_flight_metrics(keypoints, timestamp)
assert "in_flight" in metrics
```





