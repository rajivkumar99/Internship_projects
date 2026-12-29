"""Command-line interface for the Random Password Generator (Beginner Tier+).

Uses the shared cryptographically secure `generator` module (`secrets`).
"""

from __future__ import annotations

try:
    from .generator import (
        MAX_LENGTH,
        MIN_CHAR_TYPES,
        MIN_LENGTH,
        PasswordError,
        SessionHistory,
        evaluate_strength,
        generate_password,
    )
except ImportError:
    from generator import (
        MAX_LENGTH,
        MIN_CHAR_TYPES,
        MIN_LENGTH,
        PasswordError,
        SessionHistory,
        evaluate_strength,
        generate_password,
    )


def prompt_length() -> int:
    """Prompt the user until a valid password length is entered."""
    while True:
        raw = input(f"Enter password length (min {MIN_LENGTH}, max {MAX_LENGTH}): ").strip()
        if not raw:
            print(f"  [!] Please enter a number between {MIN_LENGTH} and {MAX_LENGTH}.")
            continue
        try:
            length = int(raw)
        except ValueError:
            print("  [!] Invalid input. Please enter a whole number.")
            continue

        if length < MIN_LENGTH:
            print(f"  [!] Length must be at least {MIN_LENGTH} characters.")
            continue
        if length > MAX_LENGTH:
            print(f"  [!] Length cannot exceed {MAX_LENGTH} characters.")
            continue
        return length


def prompt_yes_no(message: str, default: bool | None = None) -> bool:
    """Prompt the user for a yes/no response with validation."""
    suffix = " (y/n): "
    if default is True:
        suffix = " (Y/n): "
    elif default is False:
        suffix = " (y/N): "

    while True:
        raw = input(f"{message}{suffix}").strip().lower()
        if not raw and default is not None:
            return default
        if raw in {"y", "yes"}:
            return True
        if raw in {"n", "no"}:
            return False
        print("  [!] Please enter 'y' or 'n'.")


def prompt_character_types() -> dict[str, bool]:
    """Prompt for character categories, enforcing at least two selected types."""
    while True:
        print("\nSelect character types to include (at least 2 required):")
        use_uppercase = prompt_yes_no("  Include uppercase letters (A-Z)?", default=True)
        use_lowercase = prompt_yes_no("  Include lowercase letters (a-z)?", default=True)
        use_numbers = prompt_yes_no("  Include numbers (0-9)?", default=True)
        use_symbols = prompt_yes_no("  Include symbols (!@#$...)?", default=True)

        selected_count = sum((use_uppercase, use_lowercase, use_numbers, use_symbols))
        if selected_count == 0:
            print("  [!] No character types selected. Please choose at least 2.\n")
            continue
        if selected_count < MIN_CHAR_TYPES:
            print(f"  [!] Only 1 type selected. Please choose at least {MIN_CHAR_TYPES}.\n")
            continue

        return {
            "use_uppercase": use_uppercase,
            "use_lowercase": use_lowercase,
            "use_numbers": use_numbers,
            "use_symbols": use_symbols,
        }


def format_strength_bar(score: int, width: int = 20) -> str:
    """Return a simple ASCII progress bar for terminal output."""
    filled = round((score / 100) * width)
    return "[" + ("#" * filled) + ("-" * (width - filled)) + "]"


def run_cli() -> None:
    """Run the interactive password generator loop."""
    history = SessionHistory()
    print("=" * 56)
    print("   Random Password Generator (CLI - Secure `secrets`)")
    print("=" * 56)

    try:
        while True:
            print()
            length = prompt_length()
            char_options = prompt_character_types()
            exclude_ambiguous = prompt_yes_no(
                "  Exclude ambiguous characters (0, O, 1, l, I)?", default=False
            )

            try:
                password = generate_password(
                    length=length,
                    exclude_ambiguous=exclude_ambiguous,
                    **char_options,
                )
            except PasswordError as exc:
                print(f"\n  [!] {exc}")
                continue

            history.add(password)
            strength = evaluate_strength(password)

            print("\n" + "-" * 56)
            print(f"Generated Password : {password}")
            print(
                f"Strength           : {format_strength_bar(strength.score)} "
                f"{strength.label} ({strength.score}/100)"
            )
            print("-" * 56)

            if len(history) > 1 and prompt_yes_no("View recent session history (last 5)?", default=False):
                print("\nRecent Passwords (session only, not saved to disk):")
                for idx, item in enumerate(history.items(), start=1):
                    print(f"  {idx}. {item}")

            if not prompt_yes_no("\nGenerate another password?", default=True):
                print("\nDone. Stay safe!")
                break
    except (KeyboardInterrupt, EOFError):
        print("\n\nExiting password generator. Goodbye!")


if __name__ == "__main__":
    run_cli()
