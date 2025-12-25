# CV ML Agent Setup Guide

## Quick Start

1. **Install dependencies:**
```bash
cd cvMLAgent
pip install uv
uv pip install -r pyproject.toml
```

2. **Set up environment variables:**
Create a `.env` file with:
```
STREAM_API_KEY=your_key
STREAM_API_SECRET=your_secret
GEMINI_API_KEY=your_key  # or OPENAI_API_KEY
```

3. **Run the agent:**
```bash
python main.py
```

## Environment Variables

Required:
- `STREAM_API_KEY` - Stream video API key
- `STREAM_API_SECRET` - Stream video API secret
- `GEMINI_API_KEY` or `OPENAI_API_KEY` - LLM provider key

Optional:
- `MONGODB_URI` - MongoDB connection (for session persistence)
- `YOLO_POSE_MODEL_PATH` - Path to YOLO pose model (default: yolo11n-pose.pt)

## Model Files

Models will auto-download on first use:
- YOLO pose: `yolo11n-pose.pt`
- YOLO general: `yolo11n.pt`

Or download manually:
```bash
# YOLO models are downloaded automatically by ultralytics
# MediaPipe models are included in the package
```

## Testing

Test individual components:
```python
# Test model selector
from model_selector import MLModelSelector
selector = MLModelSelector()
models, reasoning = selector.select_models(
    user_requests=["track height off floor", "impact force"],
    technique="bb_back_handspring"
)
print(reasoning.to_dict())

# Test CV tools
from cv_tools import PoseEstimationTool
pose_tool = PoseEstimationTool()
# Use with image...
```

## Integration with videoAgent

The CV ML Agent automatically uses memory indexes from videoAgent:
- Imports `memory_retrieval.py` from `../videoAgent/`
- Accesses `COMPREHENSIVE_TECHNIQUE_METRIC_MAPPING`
- Provides compatible analysis format

Ensure videoAgent is in the parent directory or adjust import paths.







