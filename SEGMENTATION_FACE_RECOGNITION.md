# Segmentation & Face Recognition Guide

## Overview

The cvMLAgent now includes:
1. **Segmentation**: Detects athletes, beams, and person tumblings using Roboflow
2. **Face Recognition**: Identifies faces with vector index storage for cross-referencing
3. **Video Overlays**: Saves videos with all overlays (segmentation + face recognition + pose)

## Setup

### 1. Environment Variables

Add to `.env` file:

```bash
# Roboflow API Key (for segmentation)
ROBOFLOW_API_KEY=s0wETXLIwp979GIThfx2

# Face recognition uses local storage (no API key needed)
```

### 2. Install Dependencies

Already installed in `.venv`:
- `inference-sdk` - Roboflow segmentation
- `face-recognition` - Face detection and recognition
- `faiss-cpu` - Vector index for fast face matching

## Usage

### Video Inference with Overlays

```python
from infer_video import VideoInference

# Initialize with segmentation and face recognition enabled
inference = VideoInference(
    use_segmentation=True,
    use_face_recognition=True
)

# Analyze video - overlays will be saved automatically
results = inference.analyze_video(
    video_path="video.mp4",
    technique="bb_back_handspring",
    save_overlay_video=True  # Saves overlay video
)

# Access overlay video path
overlay_path = results.get("overlay_video_path")
print(f"Overlay video saved to: {overlay_path}")
```

### Face Management

#### Add a Face

```bash
python manage_faces.py add --name "John Doe" --image path/to/image.jpg
```

#### List Registered Faces

```bash
python manage_faces.py list
```

#### Remove a Face

```bash
python manage_faces.py remove --name "John Doe"
```

### Programmatic Face Management

```python
from face_recognition_tool import FaceRecognitionTool

tool = FaceRecognitionTool()

# Add face
tool.add_face_encoding("John Doe", "path/to/image.jpg")

# List faces
faces = tool.list_known_faces()
print(faces)  # ['John Doe', 'Jane Smith', ...]

# Remove face
tool.remove_face("John Doe")
```

## Features

### Segmentation

- **Detects**:**
  - Gymnasts/athletes
  - Beams
  - Person tumblings
  
- **Overlay Colors**:
  - Green: Gymnast/athlete
  - Yellow: Person
  - Blue: Beam
  - Magenta: Tumbling

- **Workflow**: Uses Roboflow workflow `find-gymnasts-beams-and-a-person-tumblings`

### Face Recognition

- **Detection**: Automatically detects faces in video frames
- **Identification**: Matches faces against stored embeddings
- **Vector Index**: Uses FAISS for fast similarity search
- **Storage**: Face embeddings saved to `face_embeddings/` directory
- **Overlay**:
  - Green box + name: Identified face
  - Red box + "Unknown": Unidentified face

### Video Overlays

The overlay video includes:
1. **Pose skeleton** (from HRNet/YOLO)
2. **Segmentation masks** (from Roboflow)
3. **Face detection boxes** (from face_recognition)
4. **Labels** (technique names, confidence scores)

## Output Structure

### Analysis Results

```json
{
  "overlay_video_path": "inference_output/video_overlay.mp4",
  "frame_results": [
    {
      "detections": {
        "segments": 2,
        "recognized_faces": 1,
        "unknown_faces": 0
      }
    }
  ]
}
```

### Face Embeddings Storage

- **Location**: `face_embeddings/`
- **Files**:
  - `embeddings.pkl` - Face encoding vectors
  - `names.json` - Associated names

## Configuration

### Segmentation Settings

Edit `segmentation_tool.py`:

```python
self.workspace_name = "mineralintelligence"
self.workflow_id = "find-gymnasts-beams-and-a-person-tumblings"
```

### Face Recognition Settings

Edit `face_recognition_tool.py`:

```python
# Tolerance for face matching (lower = stricter)
tolerance = 0.6  # Default

# FAISS distance threshold
distance_threshold = 0.6  # Default
```

## Troubleshooting

### Segmentation Not Working

1. Check Roboflow API key in `.env`
2. Verify workflow ID is correct
3. Check network connection

### Face Recognition Not Working

1. Ensure `face-recognition` is installed
2. Check that `dlib` compiled correctly (may need system dependencies)
3. Verify face images are clear and front-facing

### FAISS Issues

- Falls back to list-based matching if FAISS unavailable
- Install `faiss-cpu` for better performance with many faces

## Example Workflow

```python
# 1. Add faces to recognition system
from manage_faces import add_face
add_face("Athlete 1", "athlete1.jpg")
add_face("Athlete 2", "athlete2.jpg")

# 2. Run video inference
from infer_video import VideoInference
inference = VideoInference(use_face_recognition=True)
results = inference.analyze_video("video.mp4", save_overlay_video=True)

# 3. Check results
print(f"Overlay video: {results['overlay_video_path']}")
print(f"Recognized faces: {results['frame_results'][0]['detections']['recognized_faces']}")
```

## Notes

- Segmentation uses Roboflow API (requires internet)
- Face recognition works offline after initial setup
- Overlay video processing adds ~20-30% to processing time
- Face embeddings are stored locally (privacy-friendly)
