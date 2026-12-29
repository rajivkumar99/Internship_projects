# Task 3 — Random Password Generator

A cryptographically secure Python password generator built in **both CLI (Beginner Tier)** and **GUI (Advanced Tier)** versions using Python's `secrets` module (instead of `random`).

## Project Structure

```text
password_generator/
├── generator.py        # Core CSPRNG logic (`secrets`), validation, strength scorer, session history
├── cli.py              # Interactive command-line version (Beginner Tier+)
├── gui.py              # Tkinter desktop GUI with clipboard & history (Advanced Tier)
├── test_generator.py   # Automated unit tests
├── requirements.txt    # External dependencies (`pyperclip`)
└── README.md           # Project overview and usage guide
```

## Setup

Python 3.10+ with `tkinter` is recommended (included with the standard Python installer on Windows).

```powershell
cd password_generator
pip install -r requirements.txt
```

## How to Run

### Advanced Tier — GUI App
```powershell
python gui.py
```

### Beginner Tier — CLI App
```powershell
python cli.py
```

### Run Automated Tests
```powershell
python -m unittest test_generator.py -v
```

## Feature Checklist

### Beginner Tier
- [x] Prompt user to specify desired password length (minimum 8 characters enforced)
- [x] Prompt user to choose character types: uppercase, lowercase, numbers, symbols (at least 2 selected)
- [x] Generate and display a password matching all specified criteria
- [x] Input validation: rejects non-numeric, invalid lengths, and fewer than 2 character types
- [x] Option to generate another password without restarting

### Advanced Tier (includes all Beginner features, plus)
- [x] Tkinter GUI with synchronized slider and spinbox for length control (`8–64`) and checkboxes for character types
- [x] Uses `secrets` module (never `random`) for cryptographically secure generation
- [x] Visual password strength indicator bar and label (`Weak` / `Medium` / `Strong`) based on length and diversity
- [x] Guaranteed inclusion of at least one character from each selected category (cryptographically shuffled)
- [x] **Copy to Clipboard** button using `pyperclip`, with automatic copy on every generation
- [x] Checkbox to exclude ambiguous characters (`0`, `O`, `1`, `l`, `I`)
- [x] In-memory session history displaying the last 5 generated passwords (never persisted to disk)

## Security Notes
- Uses `secrets.choice()` and `secrets.SystemRandom().shuffle()` exclusively across all modules.
- Session history lives strictly in memory (`collections.deque(maxlen=5)`) and is discarded when the program closes.
