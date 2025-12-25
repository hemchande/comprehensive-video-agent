# Quick Start Guide

## Virtual Environment Setup

A virtual environment has been created in `.venv/` with all dependencies installed.

### Activate the Virtual Environment

**Option 1: Activate (recommended for interactive use)**
```bash
cd cvMLAgent
source .venv/bin/activate
python main.py
```

**Option 2: Use directly (for scripts)**
```bash
cd cvMLAgent
.venv/bin/python main.py
```

### Verify Installation

```bash
# Test imports
.venv/bin/python -c "import cv2, numpy, mediapipe, ultralytics; print('✅ All dependencies working!')"

# Test agent modules
.venv/bin/python -c "from model_selector import MLModelSelector; print('✅ Agent modules working!')"
```

## Installed Packages

✅ **Core Dependencies:**
- python-dotenv
- opencv-python
- numpy
- mediapipe
- ultralytics (includes torch, torchvision)

✅ **Optional (install if needed):**
- vision-agents (for full agent functionality)

## Running the Agent

### Standalone Mode (Current)
```bash
.venv/bin/python main.py
```
This runs in standalone mode (vision-agents optional).

### With Vision-Agents (Full Functionality)
```bash
# First install vision-agents
.venv/bin/pip install "vision-agents[getstream,openai,ultralytics,gemini]"

# Then run
.venv/bin/python main.py
```

## Testing Components

```bash
# Test model selector
.venv/bin/python -c "
from model_selector import MLModelSelector
selector = MLModelSelector()
models, reasoning = selector.select_models(
    user_requests=['track height off floor', 'impact force'],
    technique='bb_back_handspring'
)
print(f'Selected {len(models)} models')
print(f'Workflow: {len(reasoning.workflow_sequence)} steps')
"
```

## Reinstalling Dependencies

If you need to reinstall:
```bash
./setup_venv.sh
```

Or manually:
```bash
.venv/bin/pip install -r requirements.txt
```

## Deactivate Virtual Environment

When done:
```bash
deactivate
```







