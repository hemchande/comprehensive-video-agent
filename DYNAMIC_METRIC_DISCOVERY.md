# Dynamic Metric Discovery with Deep Research

## Overview

The cvMLAgent now supports **dynamic metric discovery** during video stream interaction. Users can request specific metrics to track or areas to improve, and the agent uses **deep research** to discover relevant metrics automatically.

## How It Works

### 1. User Request Detection

During video stream, users can say:
- "I want to track height and landing angles"
- "I want to improve my knee straightness"
- "Track impact force and improve landing technique"
- "I need to work on my rotation"

### 2. Deep Research Discovery

When a request is detected:
1. **Parse Request**: Extract what to track/improve
2. **Deep Research**: Search web for relevant metrics
3. **Discover Metrics**: Combine user requests + research findings
4. **Update Workflow**: Dynamically adjust metrics being tracked

### 3. Default Behavior

If no specific request:
- Uses **base metrics**:
  - Height off floor
  - Impact force
  - Landing bend angles
  - Knee straightness

## Usage Examples

### Example 1: Specific Tracking Request

**User**: "I want to track height off floor and landing bend angles"

**Agent Response**:
```
✅ I've discovered the following metrics to track:

**Metrics to Track:**
1. height off floor
2. landing bend angles
3. impact force
4. knee straightness

🔬 These metrics were discovered using deep research on technique standards and biomechanics.

I'll now track these metrics throughout your performance!
```

### Example 2: Improvement Request

**User**: "I want to improve my landing technique"

**Agent Response**:
```
✅ I've discovered the following metrics to track:

**Metrics to Track:**
1. landing bend angles
2. impact force
3. landing velocity
4. knee straightness
5. body alignment

**Improvement Focus:**
- landing technique

🔬 These metrics were discovered using deep research on technique standards and biomechanics.

I'll now track these metrics throughout your performance!
```

### Example 3: No Specific Request

**User**: "Analyze my back handspring"

**Agent Response**:
```
✅ I'll analyze your back handspring using default metrics:

**Metrics to Track:**
1. height off floor
2. impact force
3. landing bend angles
4. knee straightness

ℹ️  Using base metrics (deep research not available).

I'll now track these metrics throughout your performance!
```

## Integration with Agentic Workflow

### Workflow Update

When metrics are discovered:
1. **Model Selection**: Updated based on discovered metrics
2. **Workflow Sequence**: Adjusted to track new metrics
3. **Real-time Tracking**: Metrics calculated during video stream

### Dynamic Updates

The workflow can be updated multiple times:
```python
# Initial workflow
await workflow.initialize_workflow(
    technique="bb_back_handspring",
    user_requests=["height off floor"]
)

# User requests more metrics - update workflow
await workflow.initialize_workflow(
    technique="bb_back_handspring",
    user_requests=["height off floor", "impact force", "landing angles"]
)
```

## Components

### 1. DynamicMetricDiscovery

**Purpose**: Discovers metrics from user requests using deep research

**Key Methods**:
- `discover_metrics_from_request()` - Main discovery method
- `_parse_user_request()` - Parses user text
- `_combine_metrics()` - Combines user + research findings

### 2. UserRequestHandler

**Purpose**: Handles user requests during video stream

**Key Methods**:
- `handle_user_message()` - Processes user requests
- `_extract_technique()` - Extracts technique from text
- `_format_discovery_response()` - Formats response for user

### 3. Integration Points

- **Agent Instructions**: LLM instructed to detect metric requests
- **Response Parsing**: Monitors LLM responses for `METRIC_DISCOVERY:` markers
- **Workflow Updates**: Dynamically updates workflow with discovered metrics

## Request Patterns

### Track Requests

Detected patterns:
- "track X"
- "tracking X"
- "want to track X"
- "monitor X"
- "measure X"

### Improve Requests

Detected patterns:
- "improve X"
- "better X"
- "fix X"
- "work on X"
- "focus on X"

### Technique Detection

Automatically detects:
- "back handspring" → `bb_back_handspring`
- "front tuck" → `bb_front_tuck`
- "split leap" → `fx_split_leap`
- Technique codes: `bb_*`, `fx_*`, `ub_*`, `vt_*`

## Deep Research Integration

### Research Process

1. **Query Generation**: Creates research queries from user requests
2. **Web Search**: Searches for technique standards and biomechanics
3. **Metric Extraction**: Extracts key metrics from research
4. **Synthesis**: Combines user requests + research findings

### Research Sources

- Web search (Tavily API)
- FIG standards (memory indexes)
- Biomechanics research
- Technique analysis guides

## Configuration

### Base Metrics

Edit `dynamic_metric_discovery.py`:

```python
self.base_metrics = [
    "height off floor",
    "impact force",
    "landing bend angles",
    "knee straightness"
]
```

### Request Patterns

Add custom patterns in `_parse_user_request()`:

```python
track_patterns = [
    r"track\s+(.+?)(?:\.|,|$|and|or)",
    r"your_custom_pattern",
]
```

## Example Flow

```
User: "I want to track height and improve my landing"

↓

1. Parse Request
   - Track: ["height"]
   - Improve: ["landing"]

↓

2. Deep Research
   - Search: "gymnastics landing technique metrics"
   - Find: landing bend angles, impact force, landing velocity

↓

3. Discover Metrics
   - Combine: ["height off floor", "landing bend angles", "impact force", "landing velocity"]

↓

4. Update Workflow
   - Select models for discovered metrics
   - Update workflow sequence
   - Start tracking

↓

5. User Response
   "✅ Discovered 4 metrics to track..."
```

## Benefits

1. **User-Driven**: Metrics based on what user wants to track/improve
2. **Research-Informed**: Uses deep research to discover relevant metrics
3. **Dynamic**: Can update metrics during video stream
4. **Intelligent**: Combines user intent with research findings
5. **Flexible**: Falls back to base metrics if no specific request

## Notes

- Deep research requires Tavily API key
- Falls back gracefully if research unavailable
- Works with both specific and general requests
- Can be updated multiple times during stream





