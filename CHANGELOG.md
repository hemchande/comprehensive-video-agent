# Changelog

## HRNet Integration (Latest)

### Changed
- **Replaced MediaPipe with HRNet-based inference** (from hrnet-metrics-server)
- **Primary pose estimation**: HRNet (ONNX model)
- **Primary person detection**: HRNet PersonDetector (YOLOv5s6 ONNX)
- **Fallback**: YOLO pose estimation (if HRNet not available)

### Benefits
- Higher precision for detailed joint angle analysis
- Consistent with hrnet-metrics-server implementation
- Better suited for gymnastics analytics
- GPU acceleration support via ONNX Runtime

### Setup Required
- HRNet repository path (`HRNET_REPO_PATH`)
- ONNX model files:
  - `hrnet_coco_w32_256x192.onnx`
  - `yolov5s6.onnx`
- See `HRNET_SETUP.md` for details

### Model Selection
- Model selector now prefers HRNet for:
  - Stiffness measurements
  - Landing bend angles
  - Detailed joint analysis
  - Any technique requiring high precision

## Initial Release

### Features
- Agentic ML workflow with model selection reasoning
- CV tools for pose, person, face, weight detection
- Technique supervised metrics
- FIG standard reasoning from memory indexes
- Integration with videoAgent memory system







