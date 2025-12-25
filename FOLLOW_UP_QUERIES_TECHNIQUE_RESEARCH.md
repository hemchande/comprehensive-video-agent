# Follow-Up Queries and Unknown Technique Research

## Overview

The cvMLAgent now actively listens to follow-up queries, suggestions, and revisions from users, and automatically researches unknown techniques to derive appropriate metrics.

## Follow-Up Query Handling

### Supported Revision Keywords

The agent detects follow-up queries using these keywords:
- **Revisions**: "actually", "instead", "change", "update", "revise", "modify"
- **Additions**: "also", "add", "can you also"
- **Removals**: "remove", "forget", "don't track"
- **Focus Changes**: "focus on", "switch to", "different"
- **Technique Changes**: "change technique", "different technique", "new technique"

### Example Follow-Up Scenarios

#### Scenario 1: Metric Revision
**User**: "Actually, I want to track rotation speed instead of height"

**Agent Response**:
```
✅ Got it! I've updated the metrics based on your revision:

**Updated Metrics to Track:**
1. rotation speed
2. angular velocity
3. rotation count

✅ Workflow updated! I'll now track these revised metrics.
```

#### Scenario 2: Adding Metrics
**User**: "Can you also measure landing impact force?"

**Agent Response**:
```
✅ Got it! I've updated the metrics:

**Updated Metrics to Track:**
1. [existing metrics...]
2. landing impact force
3. impact acceleration

✅ Workflow updated! I'll now track these additional metrics.
```

#### Scenario 3: Technique Change
**User**: "Change technique to front handspring"

**Agent Response**:
```
✅ Updated technique to 'front handspring'!

**Metrics to Track:**
1. height off floor
2. landing bend angles
3. impact force
4. knee straightness

✅ Workflow updated for front handspring analysis.
```

## Unknown Technique Research

### When Technique Research is Triggered

The agent automatically researches a technique when:
1. **Technique not in memory mapping**: Technique is not found in existing technique mappings
2. **Agent doesn't recognize technique**: Technique name is not in common patterns
3. **User mentions new technique**: User explicitly mentions a technique the agent doesn't know

### Research Process

When an unknown technique is detected:

1. **Detection**: Agent identifies technique is unknown
2. **Deep Research Trigger**: Responds with "🔍 TECHNIQUE_RESEARCH:[technique_name]"
3. **Web Search**: Searches for:
   - Technique standards and biomechanics
   - Key metrics for that technique
   - Common errors and corrections
   - Activity-specific requirements
4. **LLM Reasoning**: Uses LLM to extract:
   - Relevant metrics from research
   - Measurement methods
   - Standards and benchmarks
5. **Workflow Update**: Initializes workflow with:
   - Discovered technique
   - Derived metrics
   - Research findings
6. **User Notification**: Informs user of research results

### Example: Unknown Technique

**User**: "Analyze my roundoff back handspring"

**Agent Detection**: 
- Technique "roundoff_back_handspring" not in mapping
- Triggers: "🔍 TECHNIQUE_RESEARCH:roundoff_back_handspring"

**Research Process**:
1. Web search: "gymnastics roundoff back handspring technique standards"
2. Web search: "roundoff back handspring biomechanics key metrics"
3. Web search: "roundoff back handspring common errors corrections"
4. LLM extracts: key metrics, standards, biomechanics

**Agent Response**:
```
🔬 I've researched the technique 'roundoff_back_handspring' and discovered the following:

**Research Findings:**
- Technique standards identified
- Biomechanical analysis available
- Common errors documented

**Metrics to Track:**
1. roundoff entry angle
2. back handspring height
3. landing impact force
4. body alignment during transition
5. rotation count

🔬 These metrics were derived from deep research on technique standards and biomechanics.

I'll now track these metrics for 'roundoff_back_handspring' throughout your performance!
```

## Implementation Details

### User Request Handler Updates

The `UserRequestHandler` now:
- Detects revision keywords
- Checks if technique is in memory mapping
- Triggers deep research for unknown techniques
- Updates workflow dynamically with revisions

### Technique Extraction

Enhanced `_extract_technique()` method:
- Handles known technique patterns
- Extracts unknown techniques from natural language
- Supports various phrase patterns:
  - "analyze my [technique]"
  - "for [technique]"
  - "doing [technique]"
  - "performing [technique]"

### Deep Research Integration

When technique is unknown:
1. `_research_unknown_technique()` is called
2. Uses `DeepSearchReasoning.research_technique()`
3. Performs web search with multiple queries
4. Extracts key metrics using LLM reasoning
5. Returns comprehensive research findings

### Workflow Updates

The workflow is updated dynamically:
- **Metric Revisions**: Metrics list is updated
- **Technique Changes**: New technique is set, metrics are rediscovered
- **Unknown Techniques**: Technique is researched, metrics are derived

## Agent Instructions

The agent is instructed to:
1. **Listen actively** to all follow-up queries
2. **Acknowledge changes** immediately
3. **Trigger research** when technique is unknown
4. **Update workflow** in real-time
5. **Confirm updates** to user

### Agent Response Patterns

**For Revisions**:
```
✅ Got it! I've updated the metrics based on your revision:
[list of updated metrics]
✅ Workflow updated!
```

**For Unknown Techniques**:
```
🔬 I've researched '[technique]' and discovered:
[research findings]
[metrics list]
✅ I'll now track these metrics for '[technique]'!
```

## Usage Examples

### Example 1: Follow-Up Metric Change
```
User: "I want to track height and landing angles"
Agent: "✅ I've discovered the following metrics to track: [list]"

User: "Actually, forget about height, focus on rotation instead"
Agent: "✅ Got it! I've updated the metrics:
       1. rotation count
       2. angular velocity
       3. landing angles
       ✅ Workflow updated!"
```

### Example 2: Unknown Technique
```
User: "Analyze my Yurchenko vault"
Agent: "🔬 I've researched 'Yurchenko vault' and discovered:
       [research findings]
       [metrics list]
       ✅ I'll now track these metrics!"
```

### Example 3: Adding Metrics
```
User: "Track my landing technique"
Agent: "✅ I've discovered: [metrics]"

User: "Can you also measure my takeoff velocity?"
Agent: "✅ Got it! I've updated:
       1. [existing metrics...]
       2. takeoff velocity
       3. takeoff acceleration
       ✅ Workflow updated!"
```

## Benefits

1. **Responsive**: Agent adapts to user feedback in real-time
2. **Flexible**: Handles any technique, even if unknown
3. **Intelligent**: Uses deep research to discover appropriate metrics
4. **Transparent**: Informs user of research and updates
5. **Dynamic**: Workflow updates without restarting

## Technical Flow

```
User Query
    ↓
Detect Revision/Technique Change
    ↓
Is Technique Known?
    ├─ Yes → Update Metrics
    └─ No → Research Technique
            ↓
        Deep Search
            ↓
        LLM Reasoning
            ↓
        Derive Metrics
            ↓
        Update Workflow
            ↓
        Notify User
```

## Future Enhancements

Potential improvements:
1. **Technique Learning**: Cache researched techniques for future use
2. **Metric Suggestions**: Suggest related metrics based on research
3. **Standards Comparison**: Compare to discovered standards automatically
4. **Multi-Technique**: Handle sequences of techniques
5. **Technique Validation**: Verify technique name with user if ambiguous



