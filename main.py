"""GrandmasPurse: a grandmother's purse, pitched as a memecoin vault.

Every grandmother's purse already behaves like a vault. It holds
everything, it yields hard candy and tissues on demand, and nobody
alive knows the total supply, because the contents have simply always
been in there, since 1987. This program spends real pitch grammar on
that scene: a first-mover claim, community ownership, a yield, and a
supply line. The pitch is welded to the name. Swap GrandmasPurse for
any other coin and the line collapses, because nothing else yields
hard candy and tissues from a vault it has carried for decades.

The bounty gate is one UTF-8 text line of 1 to 160 characters, not
only whitespace. Before writing anything, this program checks that
the line:

  - is not empty and not only whitespace
  - carries no leading or trailing whitespace, so the written line is
    exactly the judged line, with no padding around it
  - is a single line: no newline, carriage return, vertical tab,
    form feed, next-line, or Unicode line/paragraph separator
  - contains no control characters (C0, DEL, or C1)
  - contains no zero-width or invisible format characters, which
    could hide content from a reader while changing the bytes; this
    covers the named zero-width code points and, by Unicode general
    category, every format (Cf), line-separator (Zl), and
    paragraph-separator (Zp) character, including bidirectional
    controls that could reorder how the line displays
  - is at most 160 characters long
  - encodes cleanly as UTF-8

On success the line plus one trailing newline is written to
entry.txt inside $MAKEFUN_OUTPUT_DIR, or /output when that variable
is unset. The output directory is created if needed. The program is
deterministic: no network, no randomness, no clock.
"""

import os
import sys
import unicodedata

LINE = (
    "GrandmasPurse: the first community-owned vault that holds everything, "
    "yields hard candy and tissues, supply unknown since 1987."
)

MAX_CHARS = 160

# Characters that end a line even though they are not "\n": the ASCII
# line breaks plus the Unicode next-line, line separator, and
# paragraph separator code points.
LINE_BREAKS = frozenset("\n\r\v\f\x85\u2028\u2029")

# Invisible format characters: zero-width space, zero-width non-joiner
# and joiner, left-to-right and right-to-left marks, the word joiner,
# and the zero-width no-break space (byte order mark).
ZERO_WIDTH = frozenset("\u200b\u200c\u200d\u200e\u200f\u2060\ufeff")


def _is_control(ch):
    """True for C0 controls, DEL, and C1 controls."""
    code = ord(ch)
    return code < 32 or 127 <= code <= 159


def _describe(chars):
    """Render offending characters as U+XXXX code points."""
    return ", ".join(f"U+{ord(ch):04X}" for ch in chars)


def validate(line):
    """Return `line` if it passes every gate, else raise ValueError."""
    if not line:
        raise ValueError("line is empty")
    if not line.strip():
        raise ValueError("line is only whitespace")
    if line != line.strip():
        raise ValueError("line has leading or trailing whitespace")
    breaks = [ch for ch in line if ch in LINE_BREAKS]
    if breaks:
        raise ValueError(
            "line contains a line-break character: " + _describe(breaks)
        )
    controls = [ch for ch in line if _is_control(ch)]
    if controls:
        raise ValueError(
            "line contains control character(s): " + _describe(controls)
        )
    invisible = [ch for ch in line if ch in ZERO_WIDTH]
    if invisible:
        raise ValueError(
            "line contains zero-width character(s): " + _describe(invisible)
        )
    formatted = [
        ch for ch in line if unicodedata.category(ch) in ("Cf", "Zl", "Zp")
    ]
    if formatted:
        raise ValueError(
            "line contains format or separator character(s): "
            + _describe(formatted)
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
