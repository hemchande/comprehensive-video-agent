# Explicit Metric Queries Support

## Overview

The cvMLAgent now supports explicit user queries about specific metrics (rotations, angles, height off ground) and can answer them based on recorded frame inference data.

## Supported Explicit Queries

### 1. **Height Off Ground**
- **Query Examples:**
  - "What is the height off ground?"
  - "What's my height off floor?"
  - "How high did I go?"
  
- **Calculated Metrics:**
  - `height_off_floor_pixels` - Height in pixels
  - `height_off_floor_meters` - Height in meters (estimated)
  - `height_off_floor_normalized` - Normalized height (0-1)

- **Calculation Method:**
  - Uses hip center position relative to ground level (lowest ankle point)
  - Calculated from pose keypoints in each frame

### 2. **Number of Rotations**
- **Query Examples:**
  - "How many rotations did I do?"
  - "What's my rotation count?"
  - "How many spins/flips?"
  
- **Calculated Metrics:**
  - `rotation_count` - Total number of full rotations (360°)
  - `partial_rotation` - Partial rotation (0-1, where 1.0 = full 360°)
  - `current_rotation_angle` - Current body orientation angle (0-360°)
  - `angular_velocity_deg_per_sec` - Rotation speed
  - `peak_rotation_velocity_deg_per_sec` - Maximum rotation speed
  - `rotation_direction` - 1 = clockwise, -1 = counterclockwise
  - `in_rotation_phase` - Whether currently rotating

- **Calculation Method:**
  - Tracks body orientation by monitoring shoulder-hip line angle
  - Counts full 360° rotations
  - Handles wrap-around at 0°/360° boundary
  - Accumulates rotation across frames

### 3. **Angles**
- **Query Examples:**
  - "What are the angles?"
  - "What's my knee angle?"
  - "What are my joint angles?"
  - "Show me all angles"
  
- **Calculated Metrics:**
  - `knee_angle_left` / `knee_angle_right` - Knee flexion angles
  - `hip_angle_left` / `hip_angle_right` - Hip flexion angles
  - `elbow_angle_left` / `elbow_angle_right` - Elbow angles
  - `shoulder_angle_left` / `shoulder_angle_right` - Shoulder angles
  - `ankle_angle_left` / `ankle_angle_right` - Ankle angles
  - Plus extension angles, landing bend angles, etc.

- **Calculation Method:**
  - Uses 3-point joint angle calculation (point1-point2-point3)
  - Calculates angles for all major joints
  - Provides left/right and average values

## How It Works

### 1. **Metric Calculation Trigger**
When users explicitly request metrics, the system automatically calculates them:

```python
# In technique_metrics.py calculate_metrics()
if "rotation" in request_text or "rotations" in request_text:
    metrics.update(self._calculate_rotations(...))

if "angle" in request_text or "angles" in request_text:
    metrics.update(self._calculate_all_joint_angles(keypoints))

if "height" in request_text or "height off" in request_text:
    metrics.update(self._calculate_height_off_floor(keypoints))
```

### 2. **Agent Response**
The agent instructions now include guidance on:
- How to access metric values from `workflow.workflow_state["metrics"]`
- How to format responses with actual values and units
- What metric names to look for

### 3. **Frame-by-Frame Processing**
Metrics are calculated for each processed frame:
- **Height**: Calculated from hip position relative to ground
- **Rotations**: Tracked across frames, accumulating rotation count
- **Angles**: Calculated from joint keypoints in each frame

## Usage Examples

### Example 1: Height Query
**User:** "What is the height off ground?"

**Agent Response:**
```
Based on the frame inference, your height off floor is:
- 0.85 meters (estimated)
- 850 pixels
- Normalized: 0.85

This is calculated from your hip center position relative to the ground level.
```

### Example 2: Rotation Query
**User:** "How many rotations did I do?"

**Agent Response:**
```
Based on the frame analysis, you completed:
- 1.5 full rotations (540° total)
- Current rotation angle: 180° (upside down)
- Peak rotation velocity: 720°/sec
- Rotation direction: Clockwise

The rotation was tracked by monitoring your body orientation (shoulder-hip line) across all frames.
```

### Example 3: Angle Query
**User:** "What are my knee angles?"

**Agent Response:**
```
Based on the current frame, your knee angles are:
- Left knee: 165° (nearly straight)
- Right knee: 162° (nearly straight)
- Average: 163.5°

These angles are calculated from your hip-knee-ankle keypoints. A 180° angle would be fully straight.
```

## Activity Support

These explicit queries work for all activities:

### Gymnastics
- Rotations: Flips, spins, twists
- Angles: Landing angles, extension angles, joint angles
- Height: Flight height, peak height

### Fitness
- Angles: Joint angles during exercises (squat depth, range of motion)
- Height: Jump height, vertical displacement

### Yoga
- Angles: Joint angles in poses, alignment angles
- Rotations: Spinal twists, body rotations

### Posture
- Angles: Spinal alignment angles, joint angles
- Height: Not typically relevant for posture

## Technical Details

### Rotation Tracking Algorithm
1. **Body Orientation Calculation:**
   - Uses shoulder-hip line as body orientation vector
   - Calculates angle relative to vertical reference (0° = upright)

2. **Rotation Accumulation:**
   - Tracks angular change between frames
   - Handles 0°/360° wrap-around
   - Accumulates partial rotations

3. **Full Rotation Counting:**
   - Counts each 360° as 1 full rotation
   - Maintains partial rotation remainder
   - Tracks rotation direction (clockwise/counterclockwise)

### Height Calculation
1. **Ground Level Detection:**
   - Uses lowest ankle point as ground reference
   - Updates if ankles move lower

2. **Height Measurement:**
   - Calculates from hip center to ground
   - Provides pixel, meter, and normalized values

### Angle Calculation
1. **Joint Angle Formula:**
   - Uses 3-point angle calculation
   - point1-point2-point3 forms the angle at point2

2. **Angle Range:**
   - 0-180° (internal angle)
   - 180° = fully extended/straight
   - <180° = flexed/bent

## Integration Points

### Workflow Integration
- Metrics are calculated in `ml_workflow.py` during `_execute_metric_extraction`
- Stored in `workflow_state["metrics"]` for agent access
- Available for comparison with standards

### Agent Instructions
- Updated in `main.py` to include explicit query handling
- Provides metric name mappings
- Guides agent on accessing and formatting responses

### Metric Discovery
- Explicit metric requests automatically trigger calculations
- Works alongside dynamic metric discovery
- Ensures requested metrics are always calculated

## Future Enhancements

Potential improvements:
1. **Rotation Type Detection:** Distinguish flips vs spins vs twists
2. **Height Calibration:** More accurate meter conversion using reference objects
3. **Angle History:** Track angle changes over time
4. **Peak Values:** Track maximum height, maximum rotation speed, etc.
5. **Multi-Person Support:** Track rotations/angles for multiple athletes



