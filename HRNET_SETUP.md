# HRNet Setup Guide

The CV ML Agent now uses **HRNet-based inference** (from hrnet-metrics-server) instead of MediaPipe.

## HRNet Integration

The agent uses the same HRNet implementation as `hrnet-metrics-server`:
- **HRNet** for pose estimation (primary method)
- **PersonDetector** (YOLOv5s6) for person detection
- ONNX models for inference

## Setup Requirements

### 1. HRNet Repository

The agent needs access to the ONNX-HRNET repository. Set the path:

```bash
export HRNET_REPO_PATH=/path/to/ONNX-HRNET-Human-Pose-Estimation
```

Or place it in one of these default locations:
- `/Users/eishahemchand/ONNX-HRNET-Human-Pose-Estimation`
- `../ONNX-HRNET-Human-Pose-Estimation` (relative to cvMLAgent)
- `./ONNX-HRNET-Human-Pose-Estimation` (in cvMLAgent directory)

### 2. Model Files

Place ONNX model files in a `models/` directory:

**Required models:**
- `hrnet_coco_w32_256x192.onnx` - HRNet pose estimation model
- `yolov5s6.onnx` - Person detector model

**Model locations (checked in order):**
1. `cvMLAgent/models/`
2. `/app/models/` (Docker)
3. `$HRNET_MODEL_DIR/models/`
4. `$HRNET_REPO_PATH/models/`

**Or set via environment variables:**
```bash
export HRNET_MODEL_PATH=/path/to/hrnet_coco_w32_256x192.onnx
export PERSON_DETECTOR_PATH=/path/to/yolov5s6.onnx
```

### 3. Dependencies

HRNet requires:
- `onnxruntime` (for ONNX model inference)
- `opencv-python` (for image processing)
- `numpy` (for array operations)

These should already be installed in the virtual environment.

## Usage

The agent automatically uses HRNet when:
1. HRNet repository is found
2. Model files are available
3. User requests detailed metrics (stiffness, landing angles, etc.)

**Fallback:** If HRNet is not available, the agent falls back to YOLO pose estimation.

## Model Selection

The model selector automatically prefers HRNet for:
- Detailed joint angle analysis
- Stiffness measurements
- Landing bend angles
- Any technique requiring high-precision pose estimation

YOLO is used as fallback for:
- Faster inference when detailed analysis not needed
- When HRNet models are not available

## Configuration

Environment variables:

```bash
# HRNet model paths
HRNET_MODEL_PATH=/path/to/hrnet_coco_w32_256x192.onnx
PERSON_DETECTOR_PATH=/path/to/yolov5s6.onnx

# HRNet repository path
HRNET_REPO_PATH=/path/to/ONNX-HRNET-Human-Pose-Estimation

# HRNet inference settings
HRNET_CONF_THRES=0.25          # Confidence threshold
HRNET_SEARCH_REGION_RATIO=0.05 # Search region ratio
PERSON_DETECTOR_CONF=0.5       # Person detector confidence

# GPU acceleration (if available)
ENABLE_CUDA=true
```

## Verification

Test HRNet availability:

```python
from cv_tools import PoseEstimationTool

tool = PoseEstimationTool()
if tool.hrnet_model_path:
    print(f"✅ HRNet model found: {tool.hrnet_model_path}")
else:
    print("⚠️  HRNet model not found - will use YOLO fallback")
```

## Benefits of HRNet

1. **Higher Precision**: More accurate keypoint detection
2. **Better for Gymnastics**: Optimized for detailed joint angle analysis
3. **Consistent with Metrics Server**: Same implementation as hrnet-metrics-server
4. **GPU Support**: Can use CUDA for faster inference

## Troubleshooting

### HRNet not loading
- Check `HRNET_REPO_PATH` is set correctly
- Verify model files exist in expected locations
- Check logs for import errors

### Model files not found
- Place models in `cvMLAgent/models/` directory
- Or set `HRNET_MODEL_PATH` and `PERSON_DETECTOR_PATH` environment variables
- Verify file paths are correct

### Import errors
- Ensure ONNX-HRNET repository is accessible
- Check Python path includes HRNet repo
- Verify all dependencies are installed







