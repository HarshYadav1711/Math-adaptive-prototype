import random
from typing import Tuple

# Difficulty levels
DIFFICULTIES = ["Easy", "Medium", "Hard"]

# Mapping difficulty to operand ranges and operations
DIFFICULTY_CONFIG = {
    "Easy": {
        "ops": ["+" , "-"],
        "min": 1,
        "max": 10
    },
    "Medium": {
        "ops": ["+", "-", "*"],
        "min": 1,
        "max": 20
    },
    "Hard": {
        "ops": ["+", "-", "*", "/"],
        "min": 2,
        "max": 50
    }
}

def generate_puzzle(difficulty: str) -> Tuple[str, float]:
    """
    Returns (prompt_str, solution)
    Division produces integer quotient whenever possible (or rounded to 2 decimals).
    """
    config = DIFFICULTY_CONFIG.get(difficulty, DIFFICULTY_CONFIG["Easy"])
    op = random.choice(config["ops"])
    a = random.randint(config["min"], config["max"])
    b = random.randint(config["min"], config["max"])

    # Avoid division by zero
    if op == "/":
        # try to make a divisible by b for integer result, otherwise keep float
        b = random.randint(1, config["max"])
        # occasionally make exact division
        if a % b != 0 and random.random() < 0.6:
            a = a * b

    # For subtraction, sometimes swap to keep non-negative for younger kids
    if op == "-" and random.random() < 0.7:
        a, b = max(a,b), min(a,b)

    if op == "/":
        solution = a / b
        # round to two decimals for user-friendly checking
        solution = round(solution, 2)
        prompt = f"{a} / {b} = ? (round to 2 decimals)"
    elif op == "*":
        solution = a * b
        prompt = f"{a} * {b} = ?"
    elif op == "+":
        solution = a + b
        prompt = f"{a} + {b} = ?"
    else:  # '-'
        solution = a - b
        prompt = f"{a} - {b} = ?"

    return prompt, solution
