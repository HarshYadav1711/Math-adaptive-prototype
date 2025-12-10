# Technical Documentation

## System Architecture

### Overview

Math Adventures implements an adaptive learning system with four core components working in concert:

1. **Session Orchestrator** (`main.py`)
2. **Puzzle Generator** (`puzzle_generator.py`)
3. **Performance Tracker** (`tracker.py`)
4. **Adaptive Engine** (`adaptive_engine.py`)

### Data Flow

```
User Input → Puzzle Generator → Tracker → Adaptive Engine → Next Difficulty
     ↑                                                              ↓
     └────────────────── Feedback Loop ────────────────────────────┘
```

## Component Specifications

### Puzzle Generator

**File**: `src/puzzle_generator.py`

Generates arithmetic problems with difficulty-specific constraints:

| Difficulty | Operations | Operand Range | Notes |
|------------|-----------|---------------|-------|
| Easy | +, - | 1-10 | Non-negative subtraction |
| Medium | +, -, × | 1-20 | Standard arithmetic |
| Hard | +, -, ×, ÷ | 2-50 | Division with rounding tolerance |

**Key Features**:
- Avoids division by zero
- Prefers exact division results when possible
- Handles float rounding for division (2 decimal places)

### Performance Tracker

**File**: `src/tracker.py`

**Data Model**:
```python
Attempt {
    prompt: str           # Problem statement
    solution: float       # Correct answer
    response: str         # User input (raw)
    correct: bool         # Validation result
    response_time: float  # Seconds elapsed
    difficulty: str       # Difficulty level at attempt
    timestamp: float      # Unix timestamp
}
```

**Key Methods**:
- `log_attempt()`: Records a new attempt with all metadata
- `accuracy()`: Overall correctness rate
- `avg_response_time()`: Mean response time across session
- `recent_stats(n)`: Sliding window statistics (last n attempts)
- `difficulty_transitions()`: History of difficulty levels

### Adaptive Engine

**File**: `src/adaptive_engine.py`

#### Rule-Based Mode

**Decision Logic**:

```python
if last_3_correct AND avg_time < threshold[current_difficulty]:
    increase_difficulty()
elif last_3_incorrect_count <= 1 OR avg_time > threshold * 1.4:
    decrease_difficulty()
else:
    maintain_difficulty()
```

**Time Thresholds**:
- Easy: 8.0 seconds
- Medium: 10.0 seconds
- Hard: 15.0 seconds

**Rationale**: 
- Short window (3 attempts) enables rapid adaptation
- Time thresholds prevent premature difficulty increases
- Multiplicative factor (1.4x) for decrease threshold adds hysteresis

#### Machine Learning Mode

**Feature Vector**:
```python
[accuracy_last5, avg_time_last5, difficulty_index]
```

- `accuracy_last5`: Proportion correct in last 5 attempts (0.0-1.0)
- `avg_time_last5`: Mean response time in seconds
- `difficulty_index`: Numeric encoding (Easy=0, Medium=1, Hard=2)

**Model**: `SGDClassifier` with logistic loss
- **Classes**: {-1, 0, +1} (decrease, maintain, increase)
- **Update**: Incremental via `partial_fit()`
- **Initialization**: Bootstrapped with rule-based labels

**Fallback**: If model not initialized or sklearn unavailable, falls back to rule-based logic.

## Adaptive Logic Deep Dive

### Why Rule-Based First?

1. **Interpretability**: Educators and parents can understand the logic
2. **Reliability**: Deterministic behavior with small sample sizes
3. **Transparency**: Easy to audit and justify decisions
4. **Robustness**: No training data required

### Why ML as Optional?

1. **Scalability**: Can learn from accumulated data
2. **Personalization**: Potential to capture individual patterns
3. **Refinement**: Can tune sensitivity beyond fixed thresholds
4. **Demonstration**: Shows understanding of incremental learning

### Performance Metrics

**Primary Indicators**:
- **Correctness**: Binary signal of understanding
- **Response Time**: Proxy for cognitive load and fluency

**Window Selection**:
- **3 attempts** (rule-based): Balance between responsiveness and noise tolerance
- **5 attempts** (ML features): Larger sample for statistical stability

**Why These Metrics?**
- Correctness directly measures mastery
- Response time captures automaticity (fluency)
- Combined, they provide a more nuanced view than accuracy alone

## Implementation Details

### Tolerance Handling

Division results are compared with 0.05 tolerance to account for rounding:
```python
abs(solution - response) < 0.05
```

### Input Parsing

The system accepts:
- Integer inputs: `"42"`
- Float inputs: `"3.14"` or `"3,14"` (comma separator)
- Invalid inputs are treated as incorrect

### Session Persistence

**JSON Format**: Full structured data with timestamps
**CSV Format**: Tabular format for spreadsheet analysis

Both formats include all attempt metadata for post-session analysis.

## Extensibility

### Adding New Difficulty Levels

1. Update `DIFFICULTIES` list in `adaptive_engine.py` and `puzzle_generator.py`
2. Add configuration to `DIFFICULTY_CONFIG` in `puzzle_generator.py`
3. Update time thresholds in `AdaptiveEngine.rule_next()`

### Adding New Operations

1. Extend `DIFFICULTY_CONFIG` operations list
2. Add generation logic in `generate_puzzle()`
3. Ensure solution computation handles new operation

### Customizing Adaptation Logic

**Rule-Based**: Modify `AdaptiveEngine.rule_next()`
- Adjust window size (currently 3)
- Modify time thresholds
- Change decision criteria

**ML-Based**: Modify `AdaptiveEngine._features_from_stats()`
- Add/remove features
- Change feature engineering
- Adjust model hyperparameters

## Testing Considerations

### Edge Cases Handled

- Division by zero prevention
- Negative subtraction results (swapped operands)
- Invalid user input (non-numeric)
- Empty session (no attempts)
- Boundary difficulties (can't increase from Hard, can't decrease from Easy)

### Validation

- Solution correctness uses tolerance for floating-point comparison
- Response parsing handles multiple formats
- Difficulty transitions respect boundaries

## Performance Characteristics

- **Latency**: Minimal (rule-based decisions are O(1))
- **Memory**: O(n) where n = number of attempts in session
- **Scalability**: Suitable for single-user sessions; multi-user would require session isolation

## Dependencies

- **numpy**: Numerical operations and array handling
- **scikit-learn**: Optional ML functionality (SGDClassifier)
- **pandas**: Listed but not currently used (potential for future analysis)

## Future Technical Enhancements

1. **State Persistence**: Save/load learner profiles across sessions
2. **Multi-Concept Tracking**: Separate difficulty per math concept
3. **Confidence Intervals**: Statistical significance testing for transitions
4. **A/B Testing Framework**: Compare rule-based vs. ML performance
5. **Real-time Visualization**: Live performance dashboard
6. **API Interface**: RESTful API for web/mobile integration

