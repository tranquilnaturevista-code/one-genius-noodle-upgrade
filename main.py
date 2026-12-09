#!/usr/bin/env python3
"""One Instant Noodle Pack, One Genius Upgrade - entry program.

Writes one plain-text sentence to /output/entry.txt
(or $OUTPUT_DIR/entry.txt for local testing).

Candidates considered, judged in the brief's order - (1) one real
upgrade that makes the bowl restaurant-grade, (2) deliciousness,
(3) practicality, (4) vivid detail, (5) single-upgrade focus:

1. A jammy six-minute egg whose yolk melts into the broth.
   - Delicious and practical, but it is the field's most obvious
     move, and the egg enriches the bowl without changing how the
     seasoning itself tastes.
2. A knob of miso butter stirred in until glossy.
   - Rich and vivid, yet it reads as two additions at once and is
     nearly as saturated in this field as the egg.
3. A spoonful of black garlic oil drizzled over the top.
   - Smoky, inky and authentically ramen-shop, but it asks the
     home cook to source or make a specialty oil first.
4. Kewpie mayo whisked into the steaming broth.
   - Tangy, silky and practical, though the mayonnaise trick is
     widely known and can read as a hack rather than cooking.
5. Chosen: bloom the seasoning packet itself in sizzling brown
   butter. It is a single chef's move using only butter plus what
   is already in the pack, so practicality is maximal; the brief
   sizzle toasts the powdered spices instead of leaving them raw
   and dusty, and the brown butter's hazelnut richness turns the
   broth glossy enough to coat each strand. One upgrade, no
   shopping list, and the whole bowl - not just a topping - is
   transformed.

The program validates the sentence against the competition gate
before writing: UTF-8 text, 1-180 characters, not only
whitespace, a single line.
"""

import os
import sys

LINE = (
    "Bloom the seasoning packet for 10 seconds in sizzling brown "
    "butter, then add water: the broth turns toasty, hazelnut-rich "
    "and glossy, coating each strand like restaurant ramen."
)

GATE_MIN = 1
GATE_MAX = 180


def gate_problems(text):
    """Return a list of gate failures for text ([] means it passes)."""
    problems = []
    if not text.strip():
        problems.append("entry is blank or only whitespace")
    if text != text.strip():
        problems.append("entry has leading or trailing whitespace")
    if not GATE_MIN <= len(text) <= GATE_MAX:
        problems.append(
            "entry is %d characters, gate needs %d-%d"
            % (len(text), GATE_MIN, GATE_MAX)
        )
    if "\n" in text or "\r" in text:
        problems.append("entry must be a single line")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        problems.append("entry contains control characters")
    # Revision after the first local check: the brief asks for one
    # sentence, so reject a second sentence-ending mark outright
    # instead of relying on the line staying single by accident.
    if sum(text.count(mark) for mark in ".!?") != 1 or not text.endswith("."):
        problems.append("entry must be exactly one sentence ending in a period")
    return problems


def main():
    problems = gate_problems(LINE)
    if problems:
        for problem in problems:
            print("gate failure: %s" % problem, file=sys.stderr)
        return 1

    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(LINE)

    # Byte-exact read-back: text mode would translate newlines and
    # could hide a stray BOM or trailing newline, so compare the
    # raw UTF-8 bytes on disk against the chosen sentence instead.
    with open(path, "rb") as handle:
        raw = handle.read()
    if raw != LINE.encode("utf-8"):
        print("entry on disk differs from the chosen sentence", file=sys.stderr)
        return 1
    try:
        written = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        print("entry on disk is not valid UTF-8", file=sys.stderr)
        return 1
    problems = gate_problems(written)
    if problems:
        for problem in problems:
            print("gate failure on disk: %s" % problem, file=sys.stderr)
        return 1

    print(
        "Wrote entry.txt: %d characters (%d bytes)"
        % (len(written), len(written.encode("utf-8")))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
