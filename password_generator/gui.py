"""Tkinter GUI for the Random Password Generator (Advanced Tier).

Features:
- Cryptographically secure generation via `secrets`
- Synchronized slider & spinbox for password length (8-64)
- Checkboxes for uppercase, lowercase, numbers, symbols (min 2 enforced)
- Exclude ambiguous characters option (0, O, 1, l, I)
- Visual strength indicator (Weak / Medium / Strong)
- Automatic copy on generation + Copy to Clipboard button via `pyperclip`
- In-memory session history of the last 5 passwords (never saved to disk)
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

try:
    import pyperclip
except ImportError:
    pyperclip = None  # Handled gracefully in copy_to_clipboard()

try:
    from .generator import (
        GUI_MAX_LENGTH,
        HISTORY_LIMIT,
        MIN_LENGTH,
        PasswordError,
        SessionHistory,
        evaluate_strength,
        generate_password,
    )
except ImportError:
    from generator import (
        GUI_MAX_LENGTH,
        HISTORY_LIMIT,
        MIN_LENGTH,
        PasswordError,
        SessionHistory,
        evaluate_strength,
        generate_password,
    )


# Color palette (clean modern slate-light theme)
BG_APP = "#F1F5F9"
BG_CARD = "#FFFFFF"
BG_MUTED = "#F8FAFC"
BORDER_COLOR = "#E2E8F0"
TEXT_PRIMARY = "#0F172A"
TEXT_SECONDARY = "#475569"
TEXT_MUTED = "#64748B"
ACCENT = "#2563EB"
ACCENT_HOVER = "#1D4ED8"
ERROR_COLOR = "#DC2626"
SUCCESS_COLOR = "#16A34A"
WARNING_COLOR = "#D97706"


class PasswordGeneratorApp:
    """Main Tkinter application window for Task 3."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Random Password Generator")
        self.root.configure(bg=BG_APP)
        self.root.resizable(False, False)

        self.history = SessionHistory(limit=HISTORY_LIMIT)
        self.current_password = tk.StringVar(value="")
        self.length_var = tk.StringVar(value="16")
        self.scale_var = tk.IntVar(value=16)
        self.show_password = tk.BooleanVar(value=True)

        self.upper_var = tk.BooleanVar(value=True)
        self.lower_var = tk.BooleanVar(value=True)
        self.numbers_var = tk.BooleanVar(value=True)
        self.symbols_var = tk.BooleanVar(value=True)
        self.exclude_ambiguous_var = tk.BooleanVar(value=False)

        self.status_var = tk.StringVar(value="")
        self.strength_text_var = tk.StringVar(value="Strength: —")
        self._syncing_length = False

        self._configure_styles()
        self._build_ui()
        self._bind_shortcuts()
        self._center_window()

        # Generate an initial strong password on startup
        self.generate_and_display(auto_copy=True)

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("App.TFrame", background=BG_APP)
        style.configure("Card.TFrame", background=BG_CARD)
        style.configure("Muted.TFrame", background=BG_MUTED)

        style.configure(
            "Title.TLabel",
            background=BG_APP,
            foreground=TEXT_PRIMARY,
            font=("Segoe UI", 18, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background=BG_APP,
            foreground=TEXT_SECONDARY,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Section.TLabel",
            background=BG_CARD,
            foreground=TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"),
        )
        style.configure(
            "Body.TLabel",
            background=BG_CARD,
            foreground=TEXT_SECONDARY,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Hint.TLabel",
            background=BG_CARD,
            foreground=TEXT_MUTED,
            font=("Segoe UI", 8),
        )
        style.configure(
            "Status.TLabel",
            background=BG_CARD,
            foreground=SUCCESS_COLOR,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Card.TCheckbutton",
            background=BG_CARD,
            foreground=TEXT_PRIMARY,
            font=("Segoe UI", 10),
        )
        style.map(
            "Card.TCheckbutton",
            background=[("active", BG_CARD)],
        )
        style.configure(
            "Primary.TButton",
            background=ACCENT,
            foreground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            padding=(14, 8),
            borderwidth=0,
        )
        style.map(
            "Primary.TButton",
            background=[("active", ACCENT_HOVER), ("pressed", ACCENT_HOVER)],
            foreground=[("disabled", "#CBD5E1")],
        )
        style.configure(
            "Secondary.TButton",
            background=BG_MUTED,
            foreground=TEXT_PRIMARY,
            font=("Segoe UI", 9, "bold"),
            padding=(10, 7),
            borderwidth=1,
            relief="solid",
        )
        style.map(
            "Secondary.TButton",
            background=[("active", "#E2E8F0")],
        )
        style.configure(
            "Mini.TButton",
            background=BG_MUTED,
            foreground=TEXT_PRIMARY,
            font=("Segoe UI", 8),
            padding=(8, 3),
        )
        style.map(
            "Mini.TButton",
            background=[("active", "#E2E8F0")],
        )
        style.configure(
            "Strength.Horizontal.TProgressbar",
            troughcolor="#E2E8F0",
            background=SUCCESS_COLOR,
            thickness=10,
            borderwidth=0,
        )
        style.configure(
            "Card.Horizontal.TScale",
            background=BG_CARD,
            troughcolor="#E2E8F0",
        )
        self.style = style

    def _build_ui(self) -> None:
        outer = ttk.Frame(self.root, style="App.TFrame", padding=20)
        outer.pack(fill="both", expand=True)

        # Header
        header = ttk.Frame(outer, style="App.TFrame")
        header.pack(fill="x", pady=(0, 14))
        ttk.Label(header, text="Random Password Generator", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Cryptographically secure generation powered by Python's secrets module",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        # Main Password Output Card
        out_card = self._make_card(outer, fill="x", pady=(0, 12))

        pw_row = ttk.Frame(out_card, style="Card.TFrame")
        pw_row.pack(fill="x")

        self.password_entry = tk.Entry(
            pw_row,
            textvariable=self.current_password,
            font=("Consolas", 14, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_MUTED,
            readonlybackground=BG_MUTED,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER_COLOR,
            highlightcolor=ACCENT,
            state="readonly",
            show="",
        )
        self.password_entry.pack(side="left", fill="x", expand=True, ipady=8, ipadx=8)

        self.toggle_btn = ttk.Button(
            pw_row,
            text="Hide",
            width=6,
            style="Secondary.TButton",
            command=self._toggle_visibility,
        )
        self.toggle_btn.pack(side="left", padx=(8, 0))

        # Strength meter
        strength_header = ttk.Frame(out_card, style="Card.TFrame")
        strength_header.pack(fill="x", pady=(12, 4))
        self.strength_label = ttk.Label(
            strength_header,
            textvariable=self.strength_text_var,
            style="Body.TLabel",
            font=("Segoe UI", 9, "bold"),
        )
        self.strength_label.pack(side="left")

        self.strength_bar = ttk.Progressbar(
            out_card,
            style="Strength.Horizontal.TProgressbar",
            orient="horizontal",
            mode="determinate",
            maximum=100,
        )
        self.strength_bar.pack(fill="x")

        # Action buttons
        btn_row = ttk.Frame(out_card, style="Card.TFrame")
        btn_row.pack(fill="x", pady=(12, 6))

        ttk.Button(
            btn_row,
            text="Generate Password",
            style="Primary.TButton",
            command=lambda: self.generate_and_display(auto_copy=True),
        ).pack(side="left", fill="x", expand=True, padx=(0, 8))

        ttk.Button(
            btn_row,
            text="Copy to Clipboard",
            style="Secondary.TButton",
            command=self.copy_current_password,
        ).pack(side="left")

        self.status_label = ttk.Label(out_card, textvariable=self.status_var, style="Status.TLabel")
        self.status_label.pack(anchor="w")

        # Options Card
        opts_card = self._make_card(outer, fill="x", pady=(0, 12))

        ttk.Label(opts_card, text="Password Settings", style="Section.TLabel").pack(anchor="w")

        # Length slider + spinbox
        len_row = ttk.Frame(opts_card, style="Card.TFrame")
        len_row.pack(fill="x", pady=(10, 12))

        ttk.Label(
            len_row,
            text=f"Length ({MIN_LENGTH}–{GUI_MAX_LENGTH}):",
            style="Body.TLabel",
            font=("Segoe UI", 10),
        ).pack(side="left")

        self.length_scale = ttk.Scale(
            len_row,
            from_=MIN_LENGTH,
            to=GUI_MAX_LENGTH,
            orient="horizontal",
            variable=self.scale_var,
            command=self._on_scale_change,
            style="Card.Horizontal.TScale",
        )
        self.length_scale.pack(side="left", fill="x", expand=True, padx=12)

        self.length_spinbox = ttk.Spinbox(
            len_row,
            from_=MIN_LENGTH,
            to=GUI_MAX_LENGTH,
            width=4,
            textvariable=self.length_var,
            font=("Segoe UI", 10, "bold"),
            justify="center",
            command=self._on_spinbox_change,
        )
        self.length_spinbox.pack(side="left")
        self.length_spinbox.bind("<Return>", lambda _e: self._on_spinbox_change())
        self.length_spinbox.bind("<FocusOut>", lambda _e: self._on_spinbox_change())

        # Character type checkboxes (2x2 grid)
        checks_frame = ttk.Frame(opts_card, style="Card.TFrame")
        checks_frame.pack(fill="x")
        checks_frame.columnconfigure(0, weight=1)
        checks_frame.columnconfigure(1, weight=1)

        ttk.Checkbutton(
            checks_frame,
            text="Uppercase Letters (A-Z)",
            variable=self.upper_var,
            style="Card.TCheckbutton",
        ).grid(row=0, column=0, sticky="w", pady=3)
        ttk.Checkbutton(
            checks_frame,
            text="Lowercase Letters (a-z)",
            variable=self.lower_var,
            style="Card.TCheckbutton",
        ).grid(row=0, column=1, sticky="w", pady=3)
        ttk.Checkbutton(
            checks_frame,
            text="Numbers (0-9)",
            variable=self.numbers_var,
            style="Card.TCheckbutton",
        ).grid(row=1, column=0, sticky="w", pady=3)
        ttk.Checkbutton(
            checks_frame,
            text="Symbols (!@#$%...)",
            variable=self.symbols_var,
            style="Card.TCheckbutton",
        ).grid(row=1, column=1, sticky="w", pady=3)

        sep = tk.Frame(opts_card, bg=BORDER_COLOR, height=1)
        sep.pack(fill="x", pady=10)

        ttk.Checkbutton(
            opts_card,
            text="Exclude ambiguous characters (0, O, 1, l, I)",
            variable=self.exclude_ambiguous_var,
            style="Card.TCheckbutton",
        ).pack(anchor="w")

        # Session History Card
        hist_card = self._make_card(outer, fill="both", expand=True)

        hist_header = ttk.Frame(hist_card, style="Card.TFrame")
        hist_header.pack(fill="x", pady=(0, 6))

        title_box = ttk.Frame(hist_header, style="Card.TFrame")
        title_box.pack(side="left")
        ttk.Label(title_box, text=f"Session History (Last {HISTORY_LIMIT})", style="Section.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            title_box,
            text="Stored in memory only — never persisted to disk",
            style="Hint.TLabel",
        ).pack(anchor="w")

        ttk.Button(
            hist_header,
            text="Clear",
            style="Mini.TButton",
            command=self._clear_history,
        ).pack(side="right", anchor="n")

        self.history_container = ttk.Frame(hist_card, style="Card.TFrame")
        self.history_container.pack(fill="x")

        # Footer shortcut hint
        ttk.Label(
            outer,
            text="Shortcuts: Enter or Ctrl+G to generate  •  At least 2 character types required",
            style="Subtitle.TLabel",
        ).pack(anchor="center", pady=(10, 0))

    def _make_card(self, parent: tk.Widget, **pack_opts) -> ttk.Frame:
        wrapper = tk.Frame(
            parent,
            bg=BG_CARD,
            highlightthickness=1,
            highlightbackground=BORDER_COLOR,
        )
        wrapper.pack(**pack_opts)
        inner = ttk.Frame(wrapper, style="Card.TFrame", padding=16)
        inner.pack(fill="both", expand=True)
        return inner

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Control-g>", lambda _e: self.generate_and_display(auto_copy=True))
        self.root.bind("<Control-G>", lambda _e: self.generate_and_display(auto_copy=True))
        self.root.bind(
            "<Return>",
            lambda e: (
                None
                if e.widget is self.length_spinbox
                else self.generate_and_display(auto_copy=True)
            ),
        )

    def _center_window(self) -> None:
        self.root.update_idletasks()
        width = max(560, self.root.winfo_reqwidth())
        height = self.root.winfo_reqheight()
        x = (self.root.winfo_screenwidth() - width) // 2
        y = max(20, (self.root.winfo_screenheight() - height) // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _on_scale_change(self, value: str) -> None:
        if self._syncing_length:
            return
        self._syncing_length = True
        try:
            rounded = max(MIN_LENGTH, min(GUI_MAX_LENGTH, round(float(value))))
            self.scale_var.set(rounded)
            self.length_var.set(str(rounded))
        finally:
            self._syncing_length = False

    def _on_spinbox_change(self) -> None:
        if self._syncing_length:
            return
        raw = self.length_var.get().strip()
        try:
            val = int(raw)
        except ValueError:
            self._set_status(
                f"Length must be a number between {MIN_LENGTH} and {GUI_MAX_LENGTH}.",
                ERROR_COLOR,
            )
            return
        clamped = max(MIN_LENGTH, min(GUI_MAX_LENGTH, val))
        self._syncing_length = True
        try:
            self.scale_var.set(clamped)
            if clamped != val:
                self.length_var.set(str(clamped))
                self._set_status(
                    f"Length adjusted to valid range ({MIN_LENGTH}–{GUI_MAX_LENGTH}).",
                    WARNING_COLOR,
                )
        finally:
            self._syncing_length = False

    def _read_length(self) -> int:
        raw = self.length_var.get().strip()
        try:
            length = int(raw)
        except ValueError as exc:
            raise PasswordError("Password length must be a whole number.") from exc
        if length < MIN_LENGTH or length > GUI_MAX_LENGTH:
            raise PasswordError(
                f"Password length must be between {MIN_LENGTH} and {GUI_MAX_LENGTH}."
            )
        return length

    def _set_status(self, message: str, color: str = SUCCESS_COLOR) -> None:
        self.status_label.configure(foreground=color)
        self.status_var.set(message)

    def _toggle_visibility(self) -> None:
        visible = not self.show_password.get()
        self.show_password.set(visible)
        self.password_entry.configure(show="" if visible else "•")
        self.toggle_btn.configure(text="Hide" if visible else "Show")
        self._refresh_history_view()

    def _update_strength_display(self, password: str) -> None:
        result = evaluate_strength(password)
        self.strength_bar["value"] = result.score
        self.style.configure("Strength.Horizontal.TProgressbar", background=result.color)
        self.strength_label.configure(foreground=result.color)
        self.strength_text_var.set(f"Strength: {result.label} ({result.score}/100)")

    def _copy_text(self, text: str) -> tuple[bool, str]:
        if not text:
            return False, "No password to copy yet."
        if pyperclip is None:
            return False, "pyperclip is not installed. Run: pip install pyperclip"
        try:
            pyperclip.copy(text)
            return True, ""
        except Exception as exc:  # pragma: no cover - OS clipboard dependent
            return False, f"Clipboard unavailable: {exc}"

    def copy_current_password(self) -> None:
        ok, error = self._copy_text(self.current_password.get())
        if ok:
            self._set_status("Copied password to clipboard!", SUCCESS_COLOR)
        else:
            self._set_status(error, ERROR_COLOR)

    def _copy_history_item(self, password: str) -> None:
        ok, error = self._copy_text(password)
        if ok:
            self._set_status("Copied password from history to clipboard!", SUCCESS_COLOR)
        else:
            self._set_status(error, ERROR_COLOR)

    def generate_and_display(self, auto_copy: bool = True) -> None:
        try:
            length = self._read_length()
            password = generate_password(
                length=length,
                use_uppercase=self.upper_var.get(),
                use_lowercase=self.lower_var.get(),
                use_numbers=self.numbers_var.get(),
                use_symbols=self.symbols_var.get(),
                exclude_ambiguous=self.exclude_ambiguous_var.get(),
            )
        except PasswordError as exc:
            self._set_status(str(exc), ERROR_COLOR)
            return

        # Keep slider in sync if length was typed directly
        self._syncing_length = True
        try:
            self.scale_var.set(length)
        finally:
            self._syncing_length = False

        self.current_password.set(password)
        self._update_strength_display(password)
        self.history.add(password)
        self._refresh_history_view()

        if auto_copy:
            ok, error = self._copy_text(password)
            if ok:
                self._set_status("Password generated and copied to clipboard automatically.", SUCCESS_COLOR)
            else:
                self._set_status(f"Password generated ({error})", WARNING_COLOR)
        else:
            self._set_status("Password generated.", SUCCESS_COLOR)

    def _clear_history(self) -> None:
        self.history.clear()
        self._refresh_history_view()
        self._set_status("Session history cleared.", TEXT_MUTED)

    def _refresh_history_view(self) -> None:
        for child in self.history_container.winfo_children():
            child.destroy()

        items = self.history.items()
        if not items:
            ttk.Label(
                self.history_container,
                text="No passwords generated in this session yet.",
                style="Hint.TLabel",
            ).pack(anchor="w", pady=4)
            return

        masked = not self.show_password.get()
        for idx, pw in enumerate(items, start=1):
            row = tk.Frame(
                self.history_container,
                bg=BG_MUTED,
                highlightthickness=1,
                highlightbackground=BORDER_COLOR,
            )
            row.pack(fill="x", pady=2)

            tk.Label(
                row,
                text=f"{idx}.",
                bg=BG_MUTED,
                fg=TEXT_MUTED,
                font=("Segoe UI", 9, "bold"),
                width=2,
            ).pack(side="left", padx=(8, 4), pady=5)

            display = ("•" * min(len(pw), 24)) if masked else (pw if len(pw) <= 34 else pw[:31] + "...")
            tk.Label(
                row,
                text=display,
                bg=BG_MUTED,
                fg=TEXT_PRIMARY,
                font=("Consolas", 9),
                anchor="w",
            ).pack(side="left", fill="x", expand=True, pady=5)

            strength = evaluate_strength(pw)
            tk.Label(
                row,
                text=strength.label,
                bg=BG_MUTED,
                fg=strength.color,
                font=("Segoe UI", 8, "bold"),
                width=7,
            ).pack(side="left", padx=(4, 6))

            ttk.Button(
                row,
                text="Copy",
                style="Mini.TButton",
                command=lambda p=pw: self._copy_history_item(p),
            ).pack(side="right", padx=(0, 6), pady=3)


def main() -> None:
    root = tk.Tk()
    PasswordGeneratorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
