"""Check ../balancing.csv against its source sheet, and optionally against an earlier generated sheet.

    python3 stat-rework/check_sheet.py                       # rows and other columns vs the source
    python3 stat-rework/check_sheet.py --before OLD.csv      # also: which split stats moved

Rows: every item of data/source_balancing.csv appears exactly once, in the same order, and nothing else.
Other columns: identical to the source except the rows in review/other_column_changes.csv.
--before: handling, reload_time and stability of every item against OLD.csv (a sheet in the new
layout, with names followed through ../renames.csv); prints the items that changed, marking those
whose source inputs (ergonomics, weight, capacity) changed too.
"""

import argparse
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from tree import NEW_COLUMNS, NEW_STATS, REPO, read_sheet  # noqa: E402

INPUTS = ("ergonomics", "weight", "magazine_capacity")


def same(column, a, b):
    """Equal text, or a zero stat against a blank one: the sheet blanks zeroes a part need not list."""
    if a == b:
        return True
    return column not in ("weight", "price") and {a, b} <= {"", "0"}


def items(rows):
    return [r for r in rows if not r["_is_class_row"] and r.get("name")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", help="an earlier generated sheet to compare the split stats with")
    ap.add_argument("--before-source", help="the source sheet --before was generated from (marks input changes)")
    a = ap.parse_args()
    _, _, src = read_sheet(os.path.join(HERE, "data", "source_balancing.csv"))
    _, header, out = read_sheet(os.path.join(REPO, "balancing.csv"))
    bad = 0
    if header != NEW_COLUMNS:
        print("header differs from the new layout")
        bad += 1
    keys = lambda rows: [(r["class"], r["name"]) for r in rows]
    if keys(src) != keys(out):
        print("row order or set differs from the source")
        bad += 1
    names = [r["name"] for r in items(out)]
    dup = {n for n in names if names.count(n) > 1}
    if dup:
        print("duplicate rows:", sorted(dup))
        bad += 1
    print(f"rows: {len(items(src))} source items, {len(names)} sheet items, {len(set(names))} distinct")

    with open(os.path.join(HERE, "review", "other_column_changes.csv"), encoding="utf-8") as f:
        allowed = {(r["name"], r["column"]) for r in csv.DictReader(f)}
    other = [c for c in NEW_COLUMNS if c not in NEW_STATS]
    by_name = {r["name"]: r for r in items(out)}
    n_other = 0
    for r in items(src):
        for c in other:
            if not same(c, r.get(c, ""), by_name.get(r["name"], {}).get(c, "")) and (r["name"], c) not in allowed:
                print(f"other column changed: {r['name']} {c} {r.get(c, '')!r} -> {by_name[r['name']].get(c, '')!r}")
                n_other += 1
    print(f"other columns: {n_other} unlisted differences, {len(allowed)} listed changes")
    bad += n_other

    if a.before:
        with open(os.path.join(REPO, "renames.csv"), encoding="utf-8-sig") as f:
            ren = {r["old_name"]: r["new_name"] for r in csv.DictReader(f)}
        _, _, old = read_sheet(a.before)
        old = {ren.get(r["name"], r["name"]): r for r in items(old)}
        osrc = {}
        if a.before_source:
            _, _, s0 = read_sheet(a.before_source)
            osrc = {ren.get(r["name"], r["name"]): r for r in items(s0)}
        nsrc = {r["name"]: r for r in items(src)}
        added = [n for n in by_name if n not in old]
        removed = [n for n in old if n not in by_name]
        moved, explained = [], []
        for n, r in by_name.items():
            if n not in old:
                continue
            d = [(s, old[n].get(s, ""), r.get(s, "")) for s in NEW_STATS if not same(s, old[n].get(s, ""), r.get(s, ""))]
            if not d:
                continue
            inp = [c for c in INPUTS if n in osrc and osrc[n].get(c, "") != nsrc[n].get(c, "")]
            (explained if inp else moved).append((n, d, inp))
        print(f"vs {os.path.basename(a.before)}: {len(added)} items added, {len(removed)} removed")
        print(f"split stats changed with their inputs: {len(explained)}")
        for n, d, inp in explained:
            print(f"  {n}: {d} (source {', '.join(inp)} changed)")
        print(f"split stats changed with no input change: {len(moved)}")
        for n, d, _ in moved:
            print(f"  {n}: {d}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
