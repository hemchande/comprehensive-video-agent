# Video Overlay Playback Guide

## Overview

The cvMLAgent now creates overlay videos with **all three detection systems** visible during playback:

1. **Pose Skeleton** - Green lines connecting joints, green circles for keypoints
2. **Segmentation** - Colored masks for athletes, beams, and person tumblings
3. **Face Recognition** - Green boxes for identified faces, red boxes for unknown faces

## What's Included in Overlay Video

### 1. Pose Skeleton (Always Visible)
- **Green lines**: Connect body joints (shoulders, elbows, wrists, hips, knees, ankles)
- **Green circles**: Mark keypoint locations (nose, eyes, joints)
- **Real-time**: Updated every frame based on HRNet/YOLO pose estimation

### 2. Segmentation Overlays (If Enabled)
- **Green masks**: Gymnasts/athletes
- **Yellow masks**: General persons
- **Blue masks**: Beams
- **Magenta masks**: Tumbling activities
- **Bounding boxes**: With class labels and confidence scores

### 3. Face Recognition (If Enabled)
- **Green boxes**: Identified faces with name and confidence
- **Red boxes**: Unknown faces (not in database)
- **Labels**: Show name and confidence score above each face

## Usage

### Basic Usage (All Overlays Enabled)

```python
from infer_video import VideoInference

# Initialize with all overlays
inference = VideoInference(
    use_segmentation=True,      # Enable segmentation overlays
    use_face_recognition=True   # Enable face recognition overlays
)

# Analyze video - overlay video saved automatically
results = inference.analyze_video(
    video_path="video.mp4",
    save_overlay_video=True  # Save overlay video (default: True)
)

# Overlay video location
overlay_path = results.get("overlay_video_path")
print(f"Overlay video: {overlay_path}")
```

### Customize Overlays

```python
# Only pose + segmentation (no face recognition)
inference = VideoInference(
    use_segmentation=True,
    use_face_recognition=False
)

# Only pose + face recognition (no segmentation)
inference = VideoInference(
    use_segmentation=False,
    use_face_recognition=True
)

# Only pose (no other overlays)
inference = VideoInference(
    use_segmentation=False,
    use_face_recognition=False
)
```

## Overlay Video Output

### Location
- **Directory**: `inference_output/`
- **Filename**: `{original_video_name}_overlay.mp4`
- **Format**: MP4 (H.264 codec)

### Example
```
Input:  Practice1/BB_Back_Handspring_1_overlay.mp4
Output: inference_output/BB_Back_Handspring_1_overlay_overlay.mp4
```

## Overlay Rendering Order

The overlays are drawn in this order (bottom to top):

1. **Original frame** (base layer)
2. **Pose skeleton** (green lines and circles)
3. **Segmentation masks** (colored overlays with transparency)
4. **Face recognition boxes** (top layer, always visible)

This ensures:
- Pose skeleton is visible under segmentation
- Face boxes are always on top and readable
- All overlays are clearly visible

## Performance

### Processing Time
- **Pose estimation**: ~70-80ms per frame
- **Segmentation**: ~200-500ms per frame (Roboflow API call)
- **Face recognition**: ~50-100ms per frame
- **Total**: ~320-680ms per frame

### Tips for Faster Processing
1. **Disable segmentation** if not needed (saves ~200-500ms per frame)
2. **Disable face recognition** if not needed (saves ~50-100ms per frame)
3. **Use lower resolution** video for faster processing

## Troubleshooting

### Overlay Video Not Created

1. **Check `save_overlay_video=True`**:
   ```python
   results = inference.analyze_video(..., save_overlay_video=True)
   ```

2. **Check output directory**:
   ```python
   # Default: inference_output/
   # Custom: specify output_dir
   results = inference.analyze_video(..., output_dir="my_output")
   ```

3. **Check file permissions**: Ensure write access to output directory

### Overlays Not Visible

1. **Pose skeleton not showing**:
   - Check if pose detection is working (keypoints in results)
   - Verify HRNet/YOLO models are loaded

2. **Segmentation not showing**:
   - Check Roboflow API key in `.env`
   - Verify workflow ID is correct
   - Check network connection

3. **Face recognition not showing**:
   - Check if faces are detected (face_detections in results)
   - Verify face_recognition library is installed
   - Check if faces are in frame

### Overlay Quality Issues

1. **Low resolution overlays**:
   - Use higher resolution input video
   - Check video codec settings

2. **Overlays too transparent**:
   - Adjust alpha in `segmentation_tool.py`:
     ```python
     alpha=0.5  # Change to 0.7 for more opaque
     ```

## Example Output

When you run video inference, you'll get:

```
✅ Overlay video saved to: inference_output/BB_Back_Handspring_1_overlay_overlay.mp4
```

The overlay video will show:
- ✅ Green pose skeleton connecting all joints
- ✅ Colored segmentation masks for athletes/beams
- ✅ Green/red face recognition boxes with names
- ✅ All overlays synchronized with video playback

## Next Steps

1. **Add faces to recognition system**:
   ```bash
   python manage_faces.py add --name "Athlete 1" --image photo.jpg
   ```

2. **Run video inference**:
   ```bash
   python infer_video.py video.mp4
   ```

3. **View overlay video**:
   - Open `inference_output/video_overlay.mp4`
   - All overlays will be visible during playback!





