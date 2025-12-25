# Call Transcript Saving

## Overview

The cvMLAgent now automatically saves the complete transcription of the entire call between the agent and user in a text file, named with the video/call ID.

## Implementation

### Transcript Tracking

The system tracks all messages during a call:

1. **User Messages**: Captured when processed by `UserRequestHandler`
2. **Agent Responses**: Captured when sent via `agent.llm.simple_response()`
3. **Greeting**: Initial agent greeting is captured

### Storage

- **In-Memory**: Transcript entries stored in `workflow.transcript` list
- **Workflow State**: Also stored in `workflow.workflow_state["transcript"]`
- **Format**: Each entry contains:
  ```python
  {
      "role": "user" or "assistant",
      "content": "message text",
      "timestamp": "ISO timestamp"
  }
  ```

### File Saving

When the call ends, transcript is automatically saved to:
- **Location**: `stream_output/`
- **Filename**: `{activity}_{technique}_{call_id}_transcript.txt`
- **Format**: Plain text with timestamps and role labels

## File Format

```
Call Transcript
============================================================
Call ID: abc123xyz
Activity: gymnastics
Technique: back_handspring
Timestamp: 2024-12-22T14:30:22.123456
============================================================

[2024-12-22T14:30:22.123456] USER:
I want to track height and landing angles

------------------------------------------------------------

[2024-12-22T14:30:23.456789] AGENT:
✅ I've discovered the following metrics to track:

**Metrics to Track:**
1. height off floor
2. landing bend angles
3. impact force
4. knee straightness

🔬 These metrics were discovered using deep research on technique standards and biomechanics.

I'll now track these metrics throughout your performance!

------------------------------------------------------------

[2024-12-22T14:30:45.789012] USER:
Actually, I want to track rotation instead

------------------------------------------------------------

[2024-12-22T14:30:46.123456] AGENT:
✅ Got it! I've updated the metrics based on your revision:

**Updated Metrics to Track:**
1. rotation count
2. angular velocity
3. rotation speed

✅ Workflow updated! I'll now track these revised metrics.

------------------------------------------------------------
```

## Automatic Saving

The transcript is automatically saved when:
- Stream call ends (`agent.finish()` is called)
- Call is terminated
- User disconnects

The save happens in the `finally` block of `join_call()`:
```python
finally:
    # ... cleanup ...
    if workflow:
        await save_call_outputs(workflow, selected_activity, selected_technique, call_id)
```

## Call ID Usage

The transcript filename uses the `call_id` parameter from `join_call()`:
- **Primary**: `{activity}_{technique}_{call_id}_transcript.txt`
- **Fallback**: If `call_id` is not available, uses timestamp: `{activity}_{technique}_{timestamp}_transcript.txt`

## Integration Points

### 1. User Message Tracking
```python
# In user_request_handler.py
if self.workflow and hasattr(self.workflow, 'add_transcript_entry'):
    self.workflow.add_transcript_entry("user", user_text)
```

### 2. Agent Response Tracking
```python
# In main.py - when sending agent responses
if workflow and hasattr(workflow, 'add_transcript_entry'):
    workflow.add_transcript_entry("assistant", response)
await agent.llm.simple_response(text=response)
```

### 3. Call ID Storage
```python
# In join_call()
if workflow:
    workflow.set_call_id(call_id)
```

### 4. Transcript Saving
```python
# In save_call_outputs()
transcript = workflow.transcript if hasattr(workflow, 'transcript') else workflow.workflow_state.get("transcript", [])
if transcript:
    transcript_file = output_dir / f"{base_name}_transcript.txt"
    # ... write transcript to file ...
```

## Workflow Methods

### `add_transcript_entry(role, content)`
Adds a message to the transcript:
- `role`: "user" or "assistant"
- `content`: Message text
- Automatically adds timestamp

### `set_call_id(call_id)`
Stores the call ID for filename generation:
- `call_id`: The call/video ID from `join_call()`

## Output Files

When a call ends, three files are saved (all with same base name):

1. **Metrics JSON**: `{activity}_{technique}_{call_id}_metrics.json`
2. **Overlay Video**: `{activity}_{technique}_{call_id}_overlay.mp4`
3. **Transcript**: `{activity}_{technique}_{call_id}_transcript.txt`

## Example Output

```
stream_output/
├── gymnastics_back_handspring_abc123xyz_metrics.json
├── gymnastics_back_handspring_abc123xyz_overlay.mp4
└── gymnastics_back_handspring_abc123xyz_transcript.txt
```

## Notes

- **Complete Coverage**: The transcript captures all user messages processed by `UserRequestHandler` and all agent responses sent via `simple_response()`
- **Timestamps**: Each entry includes ISO timestamp for chronological ordering
- **UTF-8 Encoding**: Transcript file is saved with UTF-8 encoding to support special characters
- **Automatic**: No manual intervention needed - transcript is saved automatically when call ends

## Future Enhancements

Potential improvements:
1. **Event-Based Capture**: Hook into vision-agents event system for automatic message capture
2. **Real-Time Saving**: Save transcript incrementally during call (not just at end)
3. **JSON Format**: Option to save transcript as JSON for programmatic access
4. **Search**: Add transcript search capabilities
5. **Export**: Support for exporting transcript in different formats (CSV, JSON, etc.)

