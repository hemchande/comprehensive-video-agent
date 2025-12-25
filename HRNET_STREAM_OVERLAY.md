# HRNet for Video Stream Pose Overlay

## Overview

The video stream now uses **HRNet** as the primary method for pose estimation and overlay generation, instead of YOLO. HRNet provides more accurate keypoint detection, which is essential for detailed biomechanical analysis.

## Configuration

### Model Selection

The system is configured to:
1. **Prefer HRNet** for all pose estimation tasks
2. **Fallback to YOLO** only if HRNet is not available
3. **Use HRNet** for pose overlays in video streams

### Workflow Integration

The workflow automatically:
- Selects HRNet when initializing pose estimation steps
- Uses HRNet's `estimate_pose()` method with `method="hrnet"`
- Falls back to YOLO only if HRNet fails or is unavailable

## Code Changes

### 1. Model Selector (`model_selector.py`)
- Updated to **always prefer HRNet** for pose estimation
- HRNet is selected before YOLO in all cases

### 2. Workflow Execution (`ml_workflow.py`)
- `_execute_pose_estimation()` now defaults to `method="hrnet"`
- Explicitly sets `model_variant="hrnet"` in results

### 3. Agent Initialization (`main.py`)
- Removed YOLO processor from vision-agents processors list
- Uses `PoseEstimationTool` (HRNet) directly via workflow
- YOLO only used as fallback if HRNet unavailable

## Usage

### Automatic Selection

When the workflow initializes:
```python
# Model selector automatically chooses HRNet
selected_models = {
    ModelType.POSE_ESTIMATION: ModelVariant.HRNET  # ✅ HRNet selected
}
```

### Pose Estimation

During frame processing:
```python
# PoseEstimationTool automatically uses HRNet
pose_result = pose_tool.estimate_pose(frame, method="hrnet")
# Falls back to YOLO only if HRNet fails
```

### Overlay Generation

Pose overlays are drawn using HRNet keypoints:
```python
# Keypoints from HRNet are used for skeleton drawing
if pose_keypoints:  # HRNet keypoints
    overlay_frame = draw_pose_skeleton(overlay_frame, pose_keypoints)
```

## Benefits of HRNet

1. **Higher Accuracy**: More precise keypoint detection
2. **Better for Analysis**: Detailed joint angles for biomechanics
3. **Consistent with Metrics Server**: Same model as `hrnet-metrics-server`
4. **Better Overlays**: More accurate skeleton visualization

## Fallback Behavior

If HRNet is not available:
1. System logs warning: `⚠️ HRNet not available - falling back to YOLO`
2. YOLO is used automatically
3. Overlays still generated (with YOLO keypoints)

## Verification

To verify HRNet is being used:
1. Check logs for: `✅ HRNet available - will use HRNet for pose estimation`
2. Check workflow results: `"model_variant": "hrnet"`
3. Check pose results: `"method": "hrnet"` in keypoints

## Requirements

- HRNet model files must be available:
  - `hrnet_coco_w32_256x192.onnx`
  - `yolov5s6.onnx` (for person detection)
- HRNet repository path must be set:
  - `HRNET_REPO_PATH` environment variable, or
  - Repository at default location

## Troubleshooting

### HRNet Not Loading
- Check `HRNET_REPO_PATH` is set correctly
- Verify model files exist in `models/` directory
- Check logs for HRNet initialization errors

### YOLO Being Used Instead
- Check if HRNet model files are present
- Verify HRNet repository is accessible
- Check logs for fallback warnings

### Overlay Not Showing
- Verify pose estimation is working (check keypoints)
- Ensure frames are being processed
- Check overlay drawing code is called

## Summary

✅ **HRNet is now the primary method** for pose estimation in video streams
✅ **Automatic fallback to YOLO** if HRNet unavailable
✅ **More accurate overlays** with HRNet keypoints
✅ **Consistent with metrics server** using same model




