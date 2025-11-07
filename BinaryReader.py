#!/usr/bin/env python3
"""
DJ McAmis
CYBV373
Version 1.4
October 2, 2025

Reading Binary Files in Chunks
Exp-12.py

Notes:
- Heuristics to reduce random-looking noise:
- require at least one vowel (toggle)
- require at least N distinct letters (toggle)
- optionally drop all-caps tokens (toggle)
- Shows Top 50 in console
- Writes the full table to strings_report.txt (if chosen)
"""

import sys
import os
import re
from collections import Counter
from prettytable import PrettyTable

# -------- Config --------
CHUNK_SIZE    = 1024 * 1024   # 1 MB chunks
OVERLAP_BYTES = 14            # max_len - 1 for boundary matches
DEFAULT_PATH  = "mem.raw"

# Heuristic filters (Used to filter out the alphabet soup)
REQUIRE_VOWEL = True          # require at least one of a/e/i/o/u
MIN_DISTINCT  = 3             # require at least this many distinct letters
DROP_ALL_CAPS = False         # set True to drop pure A-Z tokens (acronyms)

TOP_N_CONSOLE = 50            # show only top N in console

# -------- Patterns --------
# continuous alphabetic strings, length 5–15 (byte regex)
wPatt = re.compile(b'[A-Za-z]{5,15}')
VOWELS = set("aeiou")


def b2s(b: bytes) -> str:
    # safe decode (ASCII subset, but be robust)
    return b.decode("utf-8", errors="ignore")


def looks_humanish(s: str) -> bool:  # looks human = True/False
    """
    Implementation of heuristic filter:
      - optional all-caps drop
      - at least one vowel
      - at least MIN_DISTINCT distinct letters
    """
    if DROP_ALL_CAPS and s.isupper():
        return False
    if REQUIRE_VOWEL and not (VOWELS & set(s.lower())):
        return False
    if MIN_DISTINCT and len(set(s.lower())) < MIN_DISTINCT:
        return False
    return True

# Convert an integer into a string with commas (1234567 -> "1,234,567")
def human_int(n: int) -> str:
    return f"{n:,}"


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH
    if not os.path.exists(path):
        print(f"[!] File not found: {path}")
        sys.exit(1)

    counts = Counter()
    total_read = 0
    tail = b""  # to show words in between chunks

    with open(path, "rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            total_read += len(chunk)

            buf = tail + chunk

            # Find matches and apply heuristics
            for m in wPatt.finditer(buf):
                word = b2s(m.group(0))
                key = word.lower()  # aggregate case-insensitively
                if looks_humanish(key):
                    counts[key] += 1

            # keep last 14 bytes to catch boundary-spanning tokens
            tail = buf[-OVERLAP_BYTES:] if len(buf) >= OVERLAP_BYTES else buf

    # Sort by count desc, then word asc
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))

    # ---- Summary table ----
    summary = PrettyTable()
    summary.field_names = ["File", "Bytes Scanned", "Unique Strings (filtered)"]
    summary.add_row([path, human_int(total_read), human_int(len(items))])

    # --- Print Banner ---   Unnecessary??
    banner_text = [
        "DJ McAmis",
        "CYBV373",
        "Scripting Assignment 8",
        "October 2 2025"
    ]
    width = max(len(line) for line in banner_text) + 4
    print("#" * width)
    for line in banner_text:
        print("# " + line.ljust(width - 4) + " #")
    print("#" * width)
    print()

    print("\n=== Scan Summary ===")
    print(summary)

    # ---- Console table (Top N) ----
    console_table = PrettyTable()
    console_table.field_names = ["String (5–15 letters)", "Occurrences"]
    for s, c in items[:TOP_N_CONSOLE]:
        console_table.add_row([s, c])

    print(f"\n=== String Occurrence Report (Top {TOP_N_CONSOLE}) ===")
    print(console_table)

    # ---- Full table (for file) ----
    full_table = PrettyTable()
    full_table.field_names = ["String (5–15 letters)", "Occurrences"]
    for s, c in items:
        full_table.add_row([s, c])

    # Optional write
    choice = input("\nSave full results to 'strings_report.txt'? (y/n): ").strip().lower()
    if choice == "y":
        with open("strings_report.txt", "w", encoding="utf-8") as out:
            out.write("=== Scan Summary ===\n")
            out.write(str(summary) + "\n\n")
            out.write("=== String Occurrence Report (All Results) ===\n")
            out.write(str(full_table) + "\n")
        print("Full results written to strings_report.txt")
    else:
        print("Results not saved.")

if __name__ == "__main__":
    main()
