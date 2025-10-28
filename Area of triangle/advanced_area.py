#!/usr/bin/env python3
"""
advanced_area.py
Fast, flexible triangle area calculator.
- Interactive prompts (default)
- CLI:    python advanced_area.py <base> <height>
- Batch:  echo "b1 h1\nb2 h2\n..." | python advanced_area.py
- Auto-NumPy for big batches, if available
"""
import os
import sys

def _read_float_interactive(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Please enter a valid number.")

def _areas_python(floats):
    it = iter(floats)
    return [0.5 * float(b) * float(h) for b, h in zip(it, it)]

def _stdin_has_data() -> bool:
    """
    Return True only if there is real data waiting on stdin.
    Avoids blocking in IDEs (like PyCharm) where stdin is a pipe without data.
    """
    # If it's a real terminal, there's no piped data
    if sys.stdin.isatty():
        return False
    # POSIX: non-blocking poll
    try:
        import select  # noqa
        r, _, _ = select.select([sys.stdin], [], [], 0.0)
        return bool(r)
    except Exception:
        # Fallback: in uncertain environments (e.g., some IDEs), don't block
        # unless explicitly forced by an env var or flag.
        return False

def main():
    argv = sys.argv[1:]

    # 1) CLI: python advanced_area.py 3 4 -> 6
    if len(argv) == 2:
        try:
            b = float(argv[0]); h = float(argv[1])
        except ValueError:
            print("Error: arguments must be numbers (usage: advanced_area.py <base> <height>)", file=sys.stderr)
            sys.exit(2)
        print(0.5 * b * h)
        return

    # 2) Batch via stdin (only if data is present)
    if _stdin_has_data():
        data = sys.stdin.buffer.read()
        parts = data.split()
        try:
            floats = list(map(float, map(bytes.decode, parts)))
        except ValueError:
            print("Error: All piped values must be numeric.", file=sys.stderr)
            sys.exit(2)

        if len(floats) == 2:
            print(0.5 * floats[0] * floats[1])
            return
        if len(floats) % 2 != 0:
            print("Error: Provide an even count of numbers (pairs of base height).", file=sys.stderr)
            sys.exit(2)

        # Auto NumPy for big batches
        if len(floats) >= 2000:
            try:
                import numpy as np
                arr = np.asarray(floats, dtype=np.float64).reshape(-1, 2)
                areas = 0.5 * arr[:, 0] * arr[:, 1]
                sys.stdout.write("\n".join(f"{x:.10g}" for x in areas) + "\n")
                return
            except Exception:
                pass

        areas = _areas_python(floats)
        sys.stdout.write("\n".join(f"{a:.10g}" for a in areas) + ("\n" if areas else ""))
        return

    # 3) Interactive prompts (default in PyCharm)
    b = _read_float_interactive("Enter base length of triangle: ")
    h = _read_float_interactive("Enter height of triangle: ")
    print(f"Area of triangle is: {0.5 * b * h:.10g}")

if __name__ == "__main__":
    main()
