"""Core cryptographically secure password generation logic.

Uses Python's `secrets` module exclusively (never `random`) so generated
passwords are suitable for security-sensitive use cases.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import secrets
import string

MIN_LENGTH = 8
MAX_LENGTH = 128
GUI_MAX_LENGTH = 64
MIN_CHAR_TYPES = 2
HISTORY_LIMIT = 5
AMBIGUOUS_CHARS = frozenset("0Ol1I")

_CSPRNG = secrets.SystemRandom()


class PasswordError(ValueError):
    """Raised when password generation parameters are invalid."""


@dataclass(frozen=True)
class StrengthResult:
    """Password strength evaluation result."""

    label: str
    score: int
    color: str


def build_char_pools(
    use_uppercase: bool = True,
    use_lowercase: bool = True,
    use_numbers: bool = True,
    use_symbols: bool = True,
    exclude_ambiguous: bool = False,
) -> list[str]:
    """Return validated non-empty character pools for selected categories."""
    selected: list[tuple[str, str]] = []
    if use_uppercase:
        selected.append(("uppercase letters", string.ascii_uppercase))
    if use_lowercase:
        selected.append(("lowercase letters", string.ascii_lowercase))
    if use_numbers:
        selected.append(("numbers", string.digits))
    if use_symbols:
        selected.append(("symbols", string.punctuation))

    if len(selected) == 0:
        raise PasswordError("Please select at least 2 character types (none selected).")
    if len(selected) < MIN_CHAR_TYPES:
        raise PasswordError(
            f"Please select at least {MIN_CHAR_TYPES} character types for a strong password."
        )

    pools: list[str] = []
    for name, chars in selected:
        if exclude_ambiguous:
            chars = "".join(ch for ch in chars if ch not in AMBIGUOUS_CHARS)
        if not chars:
            raise PasswordError(
                f"No characters remain in '{name}' after excluding ambiguous characters."
            )
        pools.append(chars)

    return pools


def generate_password(
    length: int,
    use_uppercase: bool = True,
    use_lowercase: bool = True,
    use_numbers: bool = True,
    use_symbols: bool = True,
    exclude_ambiguous: bool = False,
) -> str:
    """Generate a cryptographically secure random password.

    Guarantees at least one character from each selected category and shuffles
    the final result using `secrets.SystemRandom`.
    """
    if isinstance(length, bool) or not isinstance(length, int):
        raise PasswordError("Password length must be a whole number.")
    if length < MIN_LENGTH:
        raise PasswordError(f"Password length must be at least {MIN_LENGTH} characters.")
    if length > MAX_LENGTH:
        raise PasswordError(f"Password length cannot exceed {MAX_LENGTH} characters.")

    pools = build_char_pools(
        use_uppercase=use_uppercase,
        use_lowercase=use_lowercase,
        use_numbers=use_numbers,
        use_symbols=use_symbols,
        exclude_ambiguous=exclude_ambiguous,
    )

    if length < len(pools):
        raise PasswordError(
            f"Password length must be at least {len(pools)} to include all selected types."
        )

    # Guarantee at least one character from each selected category.
    password_chars = [secrets.choice(pool) for pool in pools]

    # Fill remaining positions from the combined character pool.
    combined_pool = "".join(pools)
    remaining = length - len(password_chars)
    password_chars.extend(secrets.choice(combined_pool) for _ in range(remaining))

    # Cryptographically secure Fisher-Yates shuffle.
    _CSPRNG.shuffle(password_chars)
    return "".join(password_chars)


def evaluate_strength(password: str) -> StrengthResult:
    """Score a password as Weak, Medium, or Strong based on length and diversity."""
    if not password:
        return StrengthResult(label="Weak", score=0, color="#DC2626")

    length = len(password)
    if length < 8:
        length_score = 10
    elif length < 10:
        length_score = 25
    elif length < 12:
        length_score = 35
    elif length < 16:
        length_score = 48
    else:
        length_score = 60

    has_upper = any(ch in string.ascii_uppercase for ch in password)
    has_lower = any(ch in string.ascii_lowercase for ch in password)
    has_digit = any(ch in string.digits for ch in password)
    has_symbol = any(ch in string.punctuation for ch in password)
    diversity = sum((has_upper, has_lower, has_digit, has_symbol))

    diversity_score = diversity * 10
    score = min(100, length_score + diversity_score)

    if length < 8 or diversity < 2:
        score = min(score, 39)

    if score >= 75:
        return StrengthResult(label="Strong", score=score, color="#16A34A")
    if score >= 50:
        return StrengthResult(label="Medium", score=score, color="#D97706")
    return StrengthResult(label="Weak", score=score, color="#DC2626")


class SessionHistory:
    """In-memory ring buffer storing the most recent passwords for the session.

    Passwords are never written to disk for security.
    """

    def __init__(self, limit: int = HISTORY_LIMIT) -> None:
        if limit < 1:
            raise ValueError("History limit must be at least 1.")
        self._items: deque[str] = deque(maxlen=limit)

    def add(self, password: str) -> None:
        self._items.appendleft(password)

    def items(self) -> list[str]:
        return list(self._items)

    def clear(self) -> None:
        self._items.clear()

    def __len__(self) -> int:
        return len(self._items)
