# Joint Velocity & Acceleration Tracking

## Overview

The cvMLAgent now tracks **joint velocities and accelerations** across frames to calculate **impact force** more accurately using **F = ma** (force = mass × acceleration).

## Features

### 1. Joint Velocity Tracking

Tracks velocity for all major joints:
- **Ankles** (left/right)
- **Knees** (left/right)
- **Hips** (left/right)
- **Shoulders** (left/right)
- **Elbows** (left/right)
- **Wrists** (left/right)
- **Center of Mass (COM)**

**Metrics Calculated:**
- `{joint}_velocity_ms` - Total velocity magnitude (m/s)
- `{joint}_vertical_velocity_ms` - Vertical velocity component (m/s, positive = downward)
- `{joint}_horizontal_velocity_ms` - Horizontal velocity component (m/s)
- `com_velocity_ms` - Center of mass velocity
- `com_vertical_velocity_ms` - COM vertical velocity

### 2. Joint Acceleration Tracking

Tracks acceleration (derivative of velocity) for all joints:
- **Ankles** (left/right)
- **Knees** (left/right)
- **Hips** (left/right)
- **Shoulders** (left/right)
- **Elbows** (left/right)
- **Wrists** (left/right)
- **Center of Mass (COM)**

**Metrics Calculated:**
- `{joint}_acceleration_ms2` - Total acceleration magnitude (m/s²)
- `{joint}_vertical_acceleration_ms2` - Vertical acceleration (m/s², positive = downward)
- `com_acceleration_ms2` - Center of mass acceleration
- `com_vertical_acceleration_ms2` - COM vertical acceleration

### 3. Impact Force Calculation

Uses acceleration to calculate impact force: **F = ma**

**Primary Method (Acceleration-Based):**
```python
impact_force_N = mass_kg × impact_acceleration_ms2
```

**Metrics:**
- `impact_force_N` - Impact force from acceleration (primary, most accurate)
- `impact_force_from_velocity_N` - Alternative calculation from velocity (for comparison)
- `impact_acceleration_ms2` - Acceleration used for force calculation
- `landing_velocity_ms` - Landing velocity (for reference)
- `left_ankle_impact_force_N` - Per-leg impact force
- `right_ankle_impact_force_N` - Per-leg impact force
- `peak_impact_detected` - Binary flag (1 = peak impact detected)
- `peak_impact_force_N` - Peak impact force when threshold exceeded

## How It Works

### Frame-by-Frame Calculation

1. **Frame 1**: Initial keypoints (no velocity/acceleration yet)
2. **Frame 2**: Calculate velocity from position change
3. **Frame 3+**: Calculate acceleration from velocity change, then impact force

### Velocity Calculation

```python
velocity = (current_position - previous_position) / time_delta
velocity_ms = velocity_pixels × pixel_to_meter_conversion
```

### Acceleration Calculation

```python
acceleration = (current_velocity - previous_velocity) / time_delta
```

### Impact Force Calculation

```python
# Primary method (most accurate)
impact_force = mass × acceleration

# Alternative method (for comparison)
impact_force_from_velocity = mass × (velocity²) / (2 × compression_distance)
```

## Usage

### Automatic Calculation

Velocity and acceleration are automatically calculated when you request:
- `"impact force"` or `"force"`
- `"velocity"`
- `"acceleration"`

```python
from infer_video import VideoInference

inference = VideoInference()

results = inference.analyze_video(
    video_path="video.mp4",
    technique="bb_back_handspring",
    user_requests=[
        "track height off floor",
        "impact force",  # Automatically includes velocity & acceleration
        "landing bend angles"
    ]
)
```

### Accessing Metrics

```python
# From frame results
for frame_result in results["frame_results"]:
    metrics = frame_result.get("metrics", {})
    
    # Velocity metrics
    ankle_velocity = metrics.get("left_ankle_velocity_ms", 0)
    vertical_velocity = metrics.get("left_ankle_vertical_velocity_ms", 0)
    
    # Acceleration metrics
    ankle_acceleration = metrics.get("left_ankle_acceleration_ms2", 0)
    vertical_acceleration = metrics.get("left_ankle_vertical_acceleration_ms2", 0)
    
    # Impact force
    impact_force = metrics.get("impact_force_N", 0)
    peak_impact = metrics.get("peak_impact_detected", 0)

# From aggregated results
aggregated = results["aggregated_metrics"]
mean_impact_force = aggregated["mean_metrics"].get("impact_force_N", 0)
max_impact_force = aggregated["max_metrics"].get("impact_force_N", 0)
```

## Metrics Available

### Velocity Metrics (per joint)
- `left_ankle_velocity_ms`
- `left_ankle_vertical_velocity_ms`
- `left_ankle_horizontal_velocity_ms`
- `right_ankle_velocity_ms`
- `right_ankle_vertical_velocity_ms`
- `right_ankle_horizontal_velocity_ms`
- `left_knee_velocity_ms`
- `right_knee_velocity_ms`
- `left_hip_velocity_ms`
- `right_hip_velocity_ms`
- `left_shoulder_velocity_ms`
- `right_shoulder_velocity_ms`
- `com_velocity_ms`
- `com_vertical_velocity_ms`

### Acceleration Metrics (per joint)
- `left_ankle_acceleration_ms2`
- `left_ankle_vertical_acceleration_ms2`
- `right_ankle_acceleration_ms2`
- `right_ankle_vertical_acceleration_ms2`
- `left_knee_acceleration_ms2`
- `right_knee_acceleration_ms2`
- `com_acceleration_ms2`
- `com_vertical_acceleration_ms2`
- `impact_acceleration_ms2`

### Impact Force Metrics
- `impact_force_N` - Primary (from acceleration)
- `impact_force_from_velocity_N` - Alternative (from velocity)
- `landing_velocity_ms` - Landing velocity
- `impact_acceleration_ms2` - Impact acceleration
- `deceleration_ms2` - Deceleration during landing
- `left_ankle_impact_force_N` - Per-leg force
- `right_ankle_impact_force_N` - Per-leg force
- `peak_impact_detected` - Binary flag
- `peak_impact_force_N` - Peak force (when > 50 m/s²)

## Configuration

### Mass Estimation

Default mass is 50kg (gymnast average). To customize:

```python
# Edit technique_metrics.py _calculate_impact_force method
mass_kg = 50.0  # Change to actual athlete weight
```

### Peak Impact Threshold

Default threshold is 50 m/s² (approximately 5g). To customize:

```python
# Edit technique_metrics.py _calculate_impact_force method
if impact_acceleration > 50.0:  # Change threshold
    metrics["peak_impact_detected"] = 1.0
```

### Pixel-to-Meter Calibration

Default assumes 1.7m person height = 1000px. To calibrate:

```python
# Edit technique_metrics.py _calculate_joint_kinematics method
pixel_to_meter = actual_height_meters / actual_height_pixels
```

## Example Output

```json
{
  "metrics": {
    "left_ankle_velocity_ms": 2.5,
    "left_ankle_vertical_velocity_ms": 2.3,
    "left_ankle_acceleration_ms2": 15.2,
    "left_ankle_vertical_acceleration_ms2": 14.8,
    "com_velocity_ms": 2.1,
    "com_vertical_velocity_ms": 1.9,
    "com_acceleration_ms2": 12.5,
    "com_vertical_acceleration_ms2": 12.0,
    "impact_force_N": 600.0,
    "impact_force_from_velocity_N": 550.0,
    "landing_velocity_ms": 2.3,
    "impact_acceleration_ms2": 12.0,
    "peak_impact_detected": 0.0
  }
}
```

## Benefits

1. **More Accurate**: Uses acceleration (F = ma) instead of velocity estimation
2. **Per-Joint Tracking**: Tracks velocity/acceleration for all major joints
3. **Center of Mass**: Tracks whole-body kinematics via COM
4. **Peak Detection**: Automatically detects significant impact events
5. **Per-Leg Analysis**: Separate impact forces for left/right leg

## Technical Details

### Time Delta Calculation

- Uses actual frame timestamps when available
- Falls back to 1/30s (30fps) if timestamp not provided
- Handles variable frame rates

### Coordinate System

- **X-axis**: Horizontal (left = negative, right = positive)
- **Y-axis**: Vertical (up = negative, down = positive)
- **Positive vertical velocity/acceleration** = downward movement (landing)

### Data Storage

- Previous keypoints stored in `self.previous_keypoints`
- Previous velocities stored in `self.previous_velocities`
- Previous timestamp stored in `self.previous_timestamp`
- Automatically updated each frame

## Notes

- **First frame**: No velocity/acceleration (needs previous frame)
- **Second frame**: Velocity calculated, no acceleration yet
- **Third frame+**: Both velocity and acceleration calculated
- **Impact force**: Uses acceleration when available, falls back to velocity-based estimation





