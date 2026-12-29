"""Unit tests for the Random Password Generator core logic and CLI helpers."""

from __future__ import annotations

import ast
from pathlib import Path
import string
import unittest

try:
    from .generator import (
        AMBIGUOUS_CHARS,
        HISTORY_LIMIT,
        MAX_LENGTH,
        MIN_LENGTH,
        PasswordError,
        SessionHistory,
        evaluate_strength,
        generate_password,
    )
except ImportError:
    from generator import (
        AMBIGUOUS_CHARS,
        HISTORY_LIMIT,
        MAX_LENGTH,
        MIN_LENGTH,
        PasswordError,
        SessionHistory,
        evaluate_strength,
        generate_password,
    )


class TestSecurityCompliance(unittest.TestCase):
    def test_uses_secrets_not_random(self) -> None:
        pkg_dir = Path(__file__).resolve().parent
        for filename in ("generator.py", "cli.py", "gui.py"):
            source = (pkg_dir / filename).read_text(encoding="utf-8")
            tree = ast.parse(source, filename=filename)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertNotEqual(
                            alias.name, "random", f"{filename} must not import random"
                        )
                elif isinstance(node, ast.ImportFrom):
                    self.assertNotEqual(
                        node.module, "random", f"{filename} must not import from random"
                    )


class TestPasswordGeneration(unittest.TestCase):
    def test_respects_length_and_guarantees_all_selected_types(self) -> None:
        for _ in range(50):
            pw = generate_password(
                length=16,
                use_uppercase=True,
                use_lowercase=True,
                use_numbers=True,
                use_symbols=True,
            )
            self.assertEqual(len(pw), 16)
            self.assertTrue(any(c in string.ascii_uppercase for c in pw))
            self.assertTrue(any(c in string.ascii_lowercase for c in pw))
            self.assertTrue(any(c in string.digits for c in pw))
            self.assertTrue(any(c in string.punctuation for c in pw))

    def test_minimum_length_with_two_types(self) -> None:
        pw = generate_password(
            length=MIN_LENGTH,
            use_uppercase=False,
            use_lowercase=True,
            use_numbers=True,
            use_symbols=False,
        )
        self.assertEqual(len(pw), MIN_LENGTH)
        self.assertTrue(any(c in string.ascii_lowercase for c in pw))
        self.assertTrue(any(c in string.digits for c in pw))
        self.assertFalse(any(c in string.ascii_uppercase for c in pw))
        self.assertFalse(any(c in string.punctuation for c in pw))

    def test_exclude_ambiguous_characters(self) -> None:
        for _ in range(50):
            pw = generate_password(
                length=32,
                use_uppercase=True,
                use_lowercase=True,
                use_numbers=True,
                use_symbols=True,
                exclude_ambiguous=True,
            )
            self.assertEqual(len(pw), 32)
            self.assertTrue(AMBIGUOUS_CHARS.isdisjoint(pw))

    def test_rejects_short_length(self) -> None:
        for bad_len in (0, 1, 7, -5):
            with self.assertRaises(PasswordError):
                generate_password(length=bad_len)

    def test_rejects_non_int_and_excessive_length(self) -> None:
        for bad_len in (True, False, 12.5, "12", MAX_LENGTH + 1):
            with self.assertRaises(PasswordError):
                generate_password(length=bad_len)  # type: ignore[arg-type]

    def test_rejects_fewer_than_two_types(self) -> None:
        with self.assertRaises(PasswordError):
            generate_password(
                length=12,
                use_uppercase=False,
                use_lowercase=False,
                use_numbers=False,
                use_symbols=False,
            )
        with self.assertRaises(PasswordError):
            generate_password(
                length=12,
                use_uppercase=True,
                use_lowercase=False,
                use_numbers=False,
                use_symbols=False,
            )

    def test_generates_unique_passwords(self) -> None:
        samples = {generate_password(16) for _ in range(100)}
        self.assertEqual(len(samples), 100)


class TestStrengthIndicator(unittest.TestCase):
    def test_empty_and_weak(self) -> None:
        self.assertEqual(evaluate_strength("").label, "Weak")
        self.assertEqual(evaluate_strength("abc1234").label, "Weak")
        self.assertEqual(evaluate_strength("onlylowercaseletters").label, "Weak")
        self.assertEqual(evaluate_strength("abcd1234").label, "Weak")

    def test_medium(self) -> None:
        self.assertEqual(evaluate_strength("Abcd1234").label, "Medium")
        self.assertEqual(evaluate_strength("abcd123456").label, "Medium")

    def test_strong(self) -> None:
        self.assertEqual(evaluate_strength("Abcd1234!@#$").label, "Strong")
        self.assertEqual(evaluate_strength("Str0ng!Pass#2026").label, "Strong")


class TestSessionHistory(unittest.TestCase):
    def test_keeps_only_last_five_newest_first(self) -> None:
        history = SessionHistory(limit=HISTORY_LIMIT)
        for i in range(7):
            history.add(f"pw_{i}")
        self.assertEqual(len(history), 5)
        self.assertEqual(history.items(), ["pw_6", "pw_5", "pw_4", "pw_3", "pw_2"])

    def test_clear(self) -> None:
        history = SessionHistory()
        history.add("secret123!")
        history.clear()
        self.assertEqual(history.items(), [])


if __name__ == "__main__":
    unittest.main()
