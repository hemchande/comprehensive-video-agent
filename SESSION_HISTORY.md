# Session Chat History & Metrics Tracking

## Overview

The agent now stores previous chats and metrics in vector indexes within the same session, allowing it to:
- **Look back at past metrics** when giving feedback
- **Compare current performance** with previous sessions
- **Track progress** over time
- **Provide contextual feedback** based on historical data

## Features

### 1. Vector-Indexed Chat History
- Stores all chat messages (user and assistant) in the session
- Uses FAISS vector index for semantic search
- Enables retrieval of relevant past conversations

### 2. Metric Snapshots
- Stores metric snapshots at each analysis point
- Tracks technique, activity, and timestamp
- Enables comparison between sessions

### 3. Historical Comparison
- Compares current metrics with past metrics
- Identifies improvements and regressions
- Calculates percentage changes

### 4. Contextual Feedback
- Generates feedback that includes historical context
- Shows progress over time
- Highlights areas of improvement

## Implementation

### Session History Manager

The `SessionHistoryManager` class handles:
- **Chat message storage** with embeddings
- **Metric snapshot storage** with embeddings
- **Vector search** for relevant past conversations
- **Metric comparison** with past sessions
- **Feedback generation** with historical context

### Storage

Session data is stored in:
- **Location**: `session_history/{session_id}.json`
- **Format**: JSON with chat messages and metric snapshots
- **Vector Indexes**: FAISS indexes for semantic search (if available)

### Integration Points

1. **Workflow Initialization**: Session history is initialized when agent joins call
2. **Metric Calculation**: Metrics are automatically stored when calculated
3. **Feedback Generation**: Feedback includes historical comparison
4. **Chat Messages**: User and assistant messages are stored

## Usage

### Automatic Storage

The system automatically:
- Stores chat messages when they occur
- Stores metric snapshots when metrics are calculated
- Compares current metrics with past metrics
- Includes historical context in feedback

### Example Flow

```
Session 1:
  User: "Analyze my back handspring"
  Agent: Calculates metrics, stores snapshot
  Metrics: height=1.2m, impact_force=500N

Session 2 (same session_id):
  User: "Analyze my back handspring again"
  Agent: Calculates metrics, compares with Session 1
  Metrics: height=1.3m, impact_force=450N
  Feedback: "📊 Progress Comparison:
            ✅ Improvements:
              • height_off_floor: 1.20 → 1.30 (+8.3%)
              • impact_force: 500.00 → 450.00 (-10.0%)"
```

## API

### SessionHistoryManager

```python
# Initialize
session_history = SessionHistoryManager(session_id="call_id")

# Add chat message
session_history.add_chat_message(
    role="user",
    content="Analyze my back handspring",
    technique="bb_back_handspring",
    activity="gymnastics"
)

# Add metric snapshot
session_history.add_metric_snapshot(
    technique="bb_back_handspring",
    activity="gymnastics",
    metrics={"height_off_floor": 1.2, "impact_force": 500}
)

# Search chat history
past_messages = session_history.search_chat_history(
    query="back handspring",
    limit=5
)

# Get past metrics
past_metrics = session_history.get_past_metrics(
    technique="bb_back_handspring",
    limit=5
)

# Compare metrics
comparison = session_history.compare_metrics(
    current_metrics={"height_off_floor": 1.3},
    technique="bb_back_handspring"
)

# Get feedback with history
feedback = session_history.get_feedback_with_history(
    current_metrics={"height_off_floor": 1.3},
    technique="bb_back_handspring",
    activity="gymnastics"
)
```

## Comparison Logic

### Improvements vs Regressions

The system determines improvements/regressions based on metric type:

**Higher is Better:**
- `height_off_floor`
- `knee_straightness`
- `posture_score`
- `range_of_motion`

**Lower is Better:**
- `impact_force`
- `rounded_back_angle`
- `forward_head_posture_cm`
- `landing_bend_angles`

### Comparison Output

```python
{
    "has_comparison": True,
    "past_timestamp": "2025-12-21T10:00:00",
    "improvements": [
        {
            "metric": "height_off_floor",
            "past": 1.20,
            "current": 1.30,
            "change": 0.10,
            "percent_change": 8.3
        }
    ],
    "regressions": [
        {
            "metric": "impact_force",
            "past": 500.0,
            "current": 550.0,
            "change": 50.0,
            "percent_change": 10.0
        }
    ],
    "unchanged": ["knee_straightness"]
}
```

## Feedback Format

The feedback includes:

1. **Progress Comparison Header**
   - Timestamp of comparison
   - Context about previous session

2. **Improvements Section**
   - List of metrics that improved
   - Past → Current values
   - Percentage change

3. **Areas to Watch Section**
   - List of metrics that regressed
   - Past → Current values
   - Percentage change

4. **First Session Message**
   - If no past metrics available
   - Encouragement message

## Dependencies

- **FAISS**: Vector index for fast similarity search
- **sentence-transformers**: Text embeddings for semantic search
- **JSON**: Storage format

## Benefits

1. **Progress Tracking**: See improvement over time
2. **Contextual Feedback**: Feedback includes historical context
3. **Motivation**: Users can see their progress
4. **Insights**: Identify patterns in performance
5. **Personalization**: Feedback tailored to user's history

## Future Enhancements

- Cross-session comparison (across different sessions)
- Trend analysis (identify long-term patterns)
- Goal tracking (compare against user-set goals)
- Export history (allow users to download their history)
