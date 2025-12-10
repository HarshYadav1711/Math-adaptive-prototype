# Math Adventures: Adaptive Learning System

> An intelligent, adaptive math learning prototype that personalizes difficulty in real-time based on learner performance, designed for educational technology applications.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Overview

**Math Adventures** is a proof-of-concept adaptive learning system that dynamically adjusts math puzzle difficulty based on real-time performance metrics. The system employs dual adaptive strategies—rule-based heuristics and optional machine learning—to maintain learners in their optimal challenge zone, maximizing engagement and learning outcomes.

### Key Highlights

- **Real-time Adaptation**: Difficulty adjusts automatically based on correctness and response time
- **Dual-Mode Engine**: Rule-based (interpretable) and ML-driven (data-adaptive) approaches
- **Comprehensive Tracking**: Session logging with JSON/CSV export for analysis
- **Performance Metrics**: Accuracy, response time, and difficulty transition tracking

## Features

### Core Functionality
- **Three Difficulty Levels**: Easy, Medium, Hard with progressive complexity
- **Arithmetic Operations**: Addition, subtraction, multiplication, and division
- **Adaptive Difficulty Adjustment**: Intelligent transitions based on recent performance
- **Session Analytics**: Detailed performance summaries and exportable logs

### Technical Capabilities
- **Rule-Based Adaptation**: Transparent, interpretable heuristics for difficulty management
- **Online Machine Learning**: Optional SGDClassifier for data-driven adaptation
- **Performance Tracking**: Response time and accuracy monitoring
- **Data Export**: JSON and CSV formats for further analysis

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd Math-adaptive-prototype
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run a learning session with default settings:
```bash
python src/main.py
```

### Command-Line Options

```bash
python src/main.py [OPTIONS]
```

**Options:**
- `--name <learner_name>`: Specify learner name (default: interactive prompt)
- `--start <difficulty>`: Starting difficulty level: `Easy`, `Medium`, or `Hard` (default: `Easy`)
- `--mode <mode>`: Adaptive engine mode: `rule` or `online-ml` (default: `rule`)
- `--n <number>`: Number of puzzles in session (default: `10`)
- `--save_dir <directory>`: Directory for session logs (default: `runs`)

### Examples

**Rule-based mode with custom settings:**
```bash
python src/main.py --name "Alex" --start Easy --mode rule --n 15
```

**Machine learning mode:**
```bash
python src/main.py --name "Sam" --start Medium --mode online-ml --n 20
```

**Quick start:**
```bash
python src/main.py --name "Student" --n 10
```

## Architecture

The system is built with a modular architecture for maintainability and extensibility:

```
src/
├── main.py              # CLI interface and session orchestration
├── puzzle_generator.py  # Math puzzle generation with difficulty levels
├── tracker.py           # Performance tracking and statistics
└── adaptive_engine.py   # Core adaptation logic (rule-based & ML)
```

### Component Overview

**`main.py`**: Entry point that orchestrates the learning session, handles user interaction, and manages the feedback loop between puzzle generation, tracking, and adaptation.

**`puzzle_generator.py`**: Generates contextually appropriate math problems based on difficulty level, ensuring age-appropriate content and avoiding edge cases (e.g., division by zero).

**`tracker.py`**: Records all attempts with metadata (prompt, solution, response, correctness, response time, difficulty) and provides statistical summaries for the adaptive engine.

**`adaptive_engine.py`**: Implements the core adaptation logic:
- **Rule-based mode**: Deterministic heuristics analyzing recent performance (last 3 attempts) with difficulty-specific time thresholds
- **ML mode**: Online SGDClassifier that learns from experience, using features derived from recent accuracy, response time, and current difficulty

## Adaptive Logic

### Rule-Based Adaptation

The default rule-based system uses a sliding window approach:

- **Increase Difficulty**: Last 3 attempts correct AND average response time below threshold
- **Decrease Difficulty**: ≤1 correct in last 3 attempts OR response time exceeds threshold
- **Maintain**: Otherwise keep current difficulty

Time thresholds are calibrated per difficulty level (Easy: 8s, Medium: 10s, Hard: 15s) to account for increasing cognitive load.

### Machine Learning Mode

The optional ML mode uses an online classifier that:
- Extracts features: recent accuracy (last 5), average response time, current difficulty index
- Predicts difficulty change: -1 (decrease), 0 (maintain), +1 (increase)
- Updates incrementally via `partial_fit` for continuous learning

## Output

### Session Summary

At the end of each session, the system displays:
- Learner name
- Overall accuracy percentage
- Average response time
- Difficulty transition history
- Recommended next difficulty level

### Log Files

Sessions are automatically saved to the `runs/` directory:
- **JSON format**: `{name}_session_{timestamp}.json` - Structured data for programmatic analysis
- **CSV format**: `{name}_session_{timestamp}.csv` - Tabular data for spreadsheet analysis

## Technical Details

For in-depth technical documentation, see [TECHNICAL.md](TECHNICAL.md).

## Design Decisions

- **Interpretability First**: Rule-based mode prioritizes transparency for educators and parents
- **Hybrid Approach**: ML mode bootstrapped with rule-based labels demonstrates practical ML integration
- **Rapid Adaptation**: Short windows (3-5 attempts) enable quick response to learner state
- **Extensibility**: Modular design allows easy extension to other subjects or difficulty schemas

## Future Enhancements

- Per-concept difficulty tracking (e.g., addition vs. fractions)
- Student profile persistence across sessions
- Noise reduction through longer smoothing windows
- Multi-concept curriculum support
- Web-based interface

## License

This project is available for educational and demonstration purposes.

---

**Built with**: Python 3.8+, NumPy, scikit-learn

