# CV ML Agent for Gymnastics Analytics



An agentic ML workflow system for comprehensive gymnastics analytics that intelligently selects and orchestrates multiple computer vision models and tools.


Video Demo: https://www.youtube.com/watch?v=yXEO8MPJADA


## Features

### 🤖 Agentic ML Workflow
- **Intelligent Model Selection**: Automatically selects appropriate ML models based on user requests and technique requirements
- **Reasoning on Sequence**: Provides reasoning for the sequence of processing steps
- **Workflow Orchestration**: Chains model outputs intelligently for comprehensive analysis

### 🔧 CV Tools
- **Face Detection**: OpenCV DNN face detection (optional)
- **Weight Detection**: Body weight/shape estimation from pose keypoints
- **Pose Estimation**: HRNet (primary, from hrnet-metrics-server) and YOLO (fallback)
- **Person Detection**: HRNet PersonDetector (primary) and YOLO (fallback)

### 📊 Technique Supervised Metrics
Calculates technique-specific metrics based on user requests:
- **Height off floor**: Hip/center of mass height above ground
- **Impact force**: Estimated from landing velocity
- **Landing bend angles**: Knee, hip, and ankle angles during landing
- **Stiffness**: Joint rigidity measurement
- **Knee straightness**: Extension angle measurement
- And more based on technique mapping

### 🧠 FIG Standard Reasoning
- **Memory Integration**: Uses existing memory indexes from videoAgent
- **Standards Comparison**: Compares metrics to FIG standards
- **Compliance Analysis**: Provides detailed compliance information

## Architecture

```
cvMLAgent/
├── main.py                    # Main agent entry point
├── model_selector.py          # ML model selection with reasoning
├── cv_tools.py               # CV tools (face, weight, pose, person)
├── technique_metrics.py       # Technique-specific metric calculation
├── memory_integration.py      # Integration with FIG standards memory
├── ml_workflow.py            # Agentic ML workflow orchestration
├── pyproject.toml            # Dependencies
├── Dockerfile                # Docker configuration
└── README.md                 # This file
```

## Setup

### Prerequisites
- Python 3.12+
- CUDA-capable GPU (optional, for faster inference)

### Installation

1. **Clone and navigate to directory:**
```bash
cd cvMLAgent
```

2. **Install dependencies:**
```bash
pip install uv
uv pip install -r pyproject.toml
```

Or using pip:
```bash
pip install -e .
```

3. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your API keys
```

4. **Download models (optional, will auto-download if not present):**
- YOLO pose model: `yolo11n-pose.pt`
- YOLO general model: `yolo11n.pt`

## Usage

### Basic Usage

```python
from main import create_agent, join_call
from vision_agents.core.agents import AgentLauncher, cli

# The agent will automatically:
# 1. Select models based on user requests
# 2. Reason about workflow sequence
# 3. Execute analysis
# 4. Compare to FIG standards

cli(AgentLauncher(create_agent=create_agent, join_call=join_call))
```

### With Technique and User Requests

```python
# Specify technique and what to track
technique = "bb_back_handspring"
user_requests = [
    "track height off floor",
    "impact force",
    "landing bend angles",
    "knee straightness"
]

# Agent will:
# 1. Select pose estimation model (HRNet for detailed analysis)
# 2. Calculate requested metrics
# 3. Compare to FIG standards for back handspring
# 4. Provide comprehensive analysis
```

### Model Selection Reasoning

The agent automatically reasons about:
- **Which models are needed**: Based on requested metrics
- **Model variants**: YOLO vs HRNet vs MediaPipe based on requirements
- **Processing sequence**: Person detection → Pose → Metrics → Standards
- **Resource constraints**: Selects models based on available resources

Example reasoning output:
```
**Model Selection Reasoning:**

**analyze_requests**: User requested: track height off floor, impact force, landing bend angles
  - required_capabilities: ['height_off_floor', 'impact_force', 'landing_bend_angles']

**determine_model_types**: Required model types: ['pose_estimation']
  - model_types: ['pose_estimation']

**select_pose_estimation**: Selected hrnet for pose_estimation
  - variant: hrnet

**Workflow Sequence:**
1. Detect and locate athlete in frame (person_detection)
2. Extract body keypoints for metric calculation (pose_estimation)
3. Calculate technique-specific metrics (metric_extraction)
4. Compare metrics to FIG standards (fig_standards_comparison)
```

## Workflow Steps

1. **Person Detection** (if needed)
   - Detects athlete in frame
   - Provides bounding box for cropping

2. **Face Detection** (optional, can run in parallel)
   - Detects face for identification/expression
   - Provides face landmarks

3. **Pose Estimation** (core step)
   - Extracts body keypoints
   - Model selected based on requirements (YOLO for speed, HRNet for detail)

4. **Weight Estimation** (optional, depends on pose)
   - Estimates body weight/shape from pose
   - Uses body proportions

5. **Metric Extraction**
   - Calculates technique-specific metrics
   - Based on user requests and technique mapping

6. **FIG Standards Comparison**
   - Compares metrics to FIG standards
   - Provides compliance analysis

## Integration

### With videoAgent
- Uses same `memory_retrieval.py` for FIG standards
- Accesses `COMPREHENSIVE_TECHNIQUE_METRIC_MAPPING`
- Provides compatible analysis format

### With hrnet-metrics-server
- Uses same HRNet implementation and ONNX models
- Same PersonDetector (YOLOv5s6) for person detection
- Compatible model paths and configuration
- See `HRNET_SETUP.md` for setup instructions

## Docker Deployment

```bash
# Build image
docker build -t cv-ml-agent .

# Run container
docker run -d \
  --name cv-ml-agent \
  --env-file .env \
  --restart unless-stopped \
  cv-ml-agent
```

## Development

### Adding New Metrics

1. Add metric calculation in `technique_metrics.py`:
```python
def _calculate_new_metric(self, keypoints: Dict[str, Any]) -> Dict[str, float]:
    # Your metric calculation
    return {"new_metric": value}
```

2. Add to `calculate_metrics()` method:
```python
if "new_metric" in request_text:
    metrics.update(self._calculate_new_metric(keypoints))
```

### Adding New Models

1. Add model variant to `ModelVariant` enum in `model_selector.py`
2. Add initialization in corresponding tool class in `cv_tools.py`
3. Add capability mapping in `_initialize_capabilities()`

## Troubleshooting

### Models not loading
- Check model files are present or will auto-download
- Verify CUDA/GPU availability if using GPU models

### Memory integration not working
- Ensure `videoAgent/memory_retrieval.py` is accessible
- Check `COMPREHENSIVE_TECHNIQUE_METRIC_MAPPING` import path

### CV tools not initializing
- Install MediaPipe: `pip install mediapipe`
- Install OpenCV: `pip install opencv-python`
- Check system dependencies (libgl, etc.)

## License

Same as parent project.

## Contributing

Follow the same structure as videoAgent for consistency.







