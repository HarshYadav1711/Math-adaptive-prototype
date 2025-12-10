import time
import argparse
from puzzle_generator import generate_puzzle, DIFFICULTIES
from tracker import Tracker
from adaptive_engine import AdaptiveEngine
import json
import os

def parse_args():
    parser = argparse.ArgumentParser(description="Math Adventures - Adaptive Learning Prototype")
    parser.add_argument("--name", type=str, default=None, help="Learner name")
    parser.add_argument("--start", type=str, choices=DIFFICULTIES, default="Easy", help="Starting difficulty")
    parser.add_argument("--mode", type=str, choices=["rule", "online-ml"], default="rule", help="Adaptive engine mode")
    parser.add_argument("--n", type=int, default=10, help="Number of puzzles in session")
    parser.add_argument("--save_dir", type=str, default="runs", help="Where to save session logs")
    return parser.parse_args()

def get_numeric_response(raw: str):
    # Accept simple numeric answers, for division allow float with rounding
    raw = raw.strip()
    try:
        if "." in raw:
            return float(raw)
        return int(raw)
    except:
        # allow comma decimal separators
        raw = raw.replace(",", ".")
        try:
            return float(raw)
        except:
            return None

def within_tolerance(solution, resp):
    # For float solutions we tolerate small rounding variations (2 decimals expected)
    try:
        if isinstance(solution, float) and not float(solution).is_integer():
            return abs(float(solution) - float(resp)) < 0.05
        return float(solution) == float(resp)
    except:
        return False

def main():
    args = parse_args()
    name = args.name or input("Enter learner name: ").strip() or "Student"
    current = args.start
    engine = AdaptiveEngine(mode=args.mode)
    tracker = Tracker()
    print(f"Welcome {name} — starting at {current} difficulty. Mode: {args.mode}.")

    for i in range(args.n):
        prompt, solution = generate_puzzle(current)
        print(f"\n[{i+1}/{args.n}] Difficulty: {current}")
        print(prompt)
        t0 = time.time()
        raw = input("> ")
        t1 = time.time()
        elapsed = round(t1 - t0, 2)
        resp = get_numeric_response(raw)
        correct = False
        if resp is not None and within_tolerance(solution, resp):
            correct = True
        tracker.log_attempt(prompt=prompt, solution=solution, response=raw, correct=correct, response_time=elapsed, difficulty=current)
        # Decide next difficulty
        next_d = engine.next_difficulty(current, tracker)
        # If engine is online-ml, update it with label based on simple rule (supervised signal)
        if engine.mode == "online-ml":
            # Compute label: desired move from current to next_d (derived from rule)
            # We'll produce a label equal to rule decision (supervised bootstrapping)
            # rule_decision = engine.rule_next(current, tracker)  # could be used
            # map to -1/0/+1 relative to current
            idx_cur = DIFFICULTIES.index(current)
            idx_n = DIFFICULTIES.index(next_d)
            label = idx_n - idx_cur
            engine.update_online(current, tracker, label_change=label)
        # Announce feedback
        print("✅ Correct!" if correct else f"❌ Incorrect. Solution: {solution}")
        print(f"Response time: {elapsed:.2f}s")
        # Transition
        if next_d != current:
            print(f"→ Difficulty changed: {current} -> {next_d}")
        current = next_d

    # End of session summary
    acc = tracker.accuracy() * 100
    avg_t = tracker.avg_response_time()
    transitions = tracker.difficulty_transitions()
    recommended_next = current
    print("\n=== Session Summary ===")
    print(f"Learner: {name}")
    print(f"Accuracy: {acc:.1f}%")
    print(f"Avg response time: {avg_t:.2f}s")
    print(f"Difficulty transitions: {transitions}")
    print(f"Recommended next level: {recommended_next}")

    # Save logs
    os.makedirs(args.save_dir, exist_ok=True)
    ts = int(time.time())
    json_path = os.path.join(args.save_dir, f"{name.replace(' ','_')}_session_{ts}.json")
    csv_path = os.path.join(args.save_dir, f"{name.replace(' ','_')}_session_{ts}.csv")
    tracker.to_json(json_path)
    tracker.to_csv(csv_path)
    print(f"\nSaved logs: {json_path} and {csv_path}")
    print("Thank you — session complete!")

if __name__ == "__main__":
    main()
