# Stream Output Guide

## Overview

When a stream call ends, the agent automatically saves:
1. **Metrics JSON** - All metrics, insights, and analysis
2. **Overlay Video** - Video with segmentation, person detection, and pose detection overlays
3. **Call Transcript** - Complete transcription of the conversation between agent and user

## Output Location

All outputs are saved to: `stream_output/`

Files are named with call_id (if available) or timestamp:
- `{activity}_{technique}_{call_id}_metrics.json`
- `{activity}_{technique}_{call_id}_overlay.mp4`
- `{activity}_{technique}_{call_id}_transcript.txt`

If call_id is not available, timestamp is used:
- `{activity}_{technique}_{timestamp}_metrics.json`
- `{activity}_{technique}_{timestamp}_overlay.mp4`
- `{activity}_{technique}_{timestamp}_transcript.txt`

Example:
- `gymnastics_back_handspring_abc123xyz_metrics.json`
- `gymnastics_back_handspring_abc123xyz_overlay.mp4`
- `gymnastics_back_handspring_abc123xyz_transcript.txt`

## Metrics JSON Structure

```json
{
  "activity": "gymnastics",
  "technique": "back_handspring",
  "timestamp": "2024-12-21T14:30:22.123456",
  "workflow_summary": {
    "technique": "back_handspring",
    "user_requests": ["height off floor", "impact force"],
    "total_steps": 5,
    "completed_steps": 5,
    "metrics": {...},
    "analysis": {...}
  },
  "metrics": {
    "height_off_floor_pixels": 850.5,
    "impact_force_N": 2450.2,
    "knee_straightness_avg": 0.92
  },
  "analysis": {
    "comparison": {
      "all_met": false,
      "gaps": [...],
      "recommendations": [...]
    }
  },
  "insights": {
    "summary": "Analyzed 15 metrics for back_handspring",
    "key_findings": [
      {
        "metric": "impact_force",
        "current": 2450.2,
        "target": 2000.0,
        "gap": 450.2,
        "status": "needs_improvement"
      }
    ],
    "recommendations": [
      "Reduce landing impact by improving landing technique"
    ],
    "performance_score": 0.7
  },
  "user_requests": ["height off floor", "impact force"],
  "selected_models": {
    "pose_estimation": "hrnet",
    "person_detection": "yolo"
  },
  "workflow_sequence": [...],
  "completed_steps": 5,
  "total_steps": 5
}
```

## Overlay Video

The overlay video includes:
1. **Pose Detection** - Green skeleton lines and keypoints
2. **Person Detection** - Bounding boxes around detected persons
3. **Segmentation** - Colored masks for athletes and equipment
4. **Face Recognition** - Face boxes with names (if enabled)

### Video Format
- **Codec**: MP4 (H.264)
- **FPS**: 30 (or detected from stream)
- **Resolution**: Same as input stream

## Frame Capture Integration

To capture frames with overlays during streaming, you need to:

1. **Process frames in workflow steps**:
   ```python
   # In your frame processing code
   overlay_frame = frame.copy()
   
   # Add pose overlay
   if pose_keypoints:
       overlay_frame = draw_pose_skeleton(overlay_frame, pose_keypoints)
   
   # Add segmentation overlay
   if segmentation_result:
       overlay_frame = draw_segmentation_overlay(overlay_frame, segmentation_result)
   
   # Add person detection overlay
   if person_detections:
       overlay_frame = draw_person_boxes(overlay_frame, person_detections)
   
   # Store frame in workflow
   workflow.add_overlay_frame(overlay_frame, fps=30.0, timestamp=current_time)
   ```

2. **Use workflow.add_overlay_frame()**:
   ```python
   workflow.add_overlay_frame(
       frame=overlay_frame,  # numpy array (BGR format)
       fps=30.0,             # frames per second
       timestamp=0.5         # optional timestamp
   )
   ```

## Automatic Saving

The outputs are automatically saved when:
- Stream call ends (`agent.finish()` is called)
- Call is terminated
- User disconnects

The save happens in the `finally` block of `join_call()`:
```python
finally:
    # ... cleanup ...
    if workflow:
        await save_call_outputs(workflow, selected_activity, selected_technique)
```

## Transcript Format

The transcript file contains the complete conversation:

```
Call Transcript
============================================================
Call ID: abc123xyz
Activity: gymnastics
Technique: back_handspring
Timestamp: 2024-12-22T14:30:22.123456
============================================================

[2024-12-22T14:30:22.123456] USER:
I want to track height and landing angles

------------------------------------------------------------

[2024-12-22T14:30:23.456789] AGENT:
✅ I've discovered the following metrics to track:

**Metrics to Track:**
1. height off floor
2. landing bend angles
3. impact force
4. knee straightness

🔬 These metrics were discovered using deep research on technique standards and biomechanics.

I'll now track these metrics throughout your performance!

------------------------------------------------------------
```

## Usage Example

```python
# During streaming, frames and transcript are automatically captured
# When call ends, outputs are saved automatically

# After call ends, check:
# stream_output/gymnastics_back_handspring_abc123xyz_metrics.json
# stream_output/gymnastics_back_handspring_abc123xyz_overlay.mp4
# stream_output/gymnastics_back_handspring_abc123xyz_transcript.txt
```

## Insights Generation

The insights are automatically generated from:
- **Metrics**: All calculated metrics
- **Standards Comparison**: Gaps and recommendations
- **Performance Score**: Overall performance rating (0-1)

### Key Findings
- Top 5 metrics that need improvement
- Current vs target values
- Gap analysis

### Recommendations
- Actionable feedback from standards comparison
- Historical feedback (if session history available)

## Troubleshooting

### No Video Saved
- **Check**: Are frames being captured during processing?
- **Solution**: Ensure `workflow.add_overlay_frame()` is called for each processed frame

### Empty Metrics JSON
- **Check**: Did workflow complete successfully?
- **Solution**: Ensure workflow steps executed and metrics were calculated

### Video Not Playing
- **Check**: Video codec compatibility
- **Solution**: Try converting with ffmpeg: `ffmpeg -i input.mp4 -c:v libx264 output.mp4`

## Notes

- Frames are stored in memory during streaming
- Large videos may require significant memory
- Consider frame sampling for long streams (e.g., every Nth frame)
- Video is saved only if frames were captured during processing




