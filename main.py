"""GrandmasPurse — a one-line memecoin pitch.

The joke: every grandmother's purse is already a crypto vault. It holds
everything, it yields hard candy and tissues on demand, and nobody alive
knows the total supply — it has simply always been in there, since 1987.
The pitch borrows real memecoin grammar ("the first community-owned
vault", "yields", "supply unknown") and spends it on the one object that
makes those words literally true. Swap the name for any other coin and
the pitch breaks: nothing else yields hard candy and tissues.

Gates enforced before anything is written (the bounty gate is 1-160
characters of UTF-8 text, not only whitespace, in a single line):
  - non-empty
  - not only whitespace
  - no leading or trailing whitespace (the written line must be exactly
    the judged line, with no padding a reader could mistake for content)
  - single line (no "\\n" or "\\r" anywhere)
  - no control characters (C0 controls or DEL) anywhere in the line
  - length <= 160 characters
  - UTF-8 encodable

On success the line plus a trailing newline is written to entry.txt
inside $MAKEFUN_OUTPUT_DIR (or /output when unset), creating the
directory if needed. Deterministic: no network, no randomness.
"""

import os
import sys

LINE = (
    "GrandmasPurse: the first community-owned vault that holds everything, "
    "yields hard candy and tissues, supply unknown since 1987."
)

MAX_CHARS = 160


def validate(line):
    """Raise ValueError with a reason if `line` fails any gate."""
    if not line:
        raise ValueError("line is empty")
    if not line.strip():
        raise ValueError("line is only whitespace")
    if line != line.strip():
        raise ValueError("line has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line contains a newline; entry must be a single line")
    bad = [ch for ch in line if ord(ch) < 32 or ord(ch) == 127]
    if bad:
        raise ValueError(
            "line contains control character(s): "
            + ", ".join(f"U+{ord(ch):04X}" for ch in bad)
        )
    if len(line) > MAX_CHARS:
        raise ValueError(f"line is {len(line)} chars; gate is <= {MAX_CHARS}")
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(f"line is not UTF-8 encodable: {exc}") from exc
    return line


def main():
    try:
        line = validate(LINE)
    except ValueError as exc:
        print(f"gate failure: {exc}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    print(f"wrote {path} ({len(line)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
