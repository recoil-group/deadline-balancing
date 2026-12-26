"""Generate the reworked balancing.csv from the old sheet plus rule and override data.

    python stat-rework/generate.py --write         # write ../balancing.csv and review sheets
    python stat-rework/generate.py --preview stock # print one family's result, write nothing
    python stat-rework/generate.py --calibrate     # recompute weapon base values (see weapons.py)
    python stat-rework/generate.py --floor         # re-derive the stock-build stability floor, then calibrate

Inputs (all in stat-rework/):
    data/source_balancing.csv   the old sheet (main at 622a0b9), never edited
    data/raw/*.json             Studio dumps (tree, weapons, official setups)
    rules/__init__.py           pricing and default family splits
    rules/<family>.py           per-family rules
    overrides/<family>.csv      hand-tuned values, one note per row
    values/*.csv                final values for named parts, from any file there; nothing after
                                them changes them
    weapon_bases.csv            base handling / reload_time / stability for weapon rows
"""

import argparse
import csv
import glob
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import profiles  # noqa: E402
import reload_scope  # noqa: E402
import rounding  # noqa: E402
import rules  # noqa: E402
import strength  # noqa: E402
from analysis import WEAPON_CLASSES, slot_groups  # noqa: E402
from families import family  # noqa: E402
from tree import NEW_COLUMNS, NEW_STATS, REPO, Tree, num, read_sheet  # noqa: E402

SOURCE = os.path.join(HERE, "data", "source_balancing.csv")
OUTPUT = os.path.join(REPO, "balancing.csv")
OTHER_COLUMNS = [c for c in NEW_COLUMNS[4:] if c not in NEW_STATS]


def rnd(stat, x):
    """Sheet precision: handling and stability to 0.5, reload_time to 0.001. Values are already on
    the round-8 grid (rounding.py) when they get here; this only guards the format."""
    return round(x, 3) + 0.0 if stat == "reload_time" else rules.round_half(x)


def fmt(x, stat=None):
    if x is None:
        return ""
    if isinstance(x, float):
        x = rnd(stat, x)
        if x.is_integer():
            return str(int(x))
        return f"{x:.3f}".rstrip("0") if stat == "reload_time" else str(x)
    return str(x)


def load_overrides():
    out = {}
    for path in sorted(glob.glob(os.path.join(HERE, "overrides", "*.csv"))):
        src = os.path.basename(path)
        try:
            with open(path, encoding="utf-8-sig", newline="") as f:
                file_rows = list(csv.DictReader(f))
        except Exception as e:
            print(f"warning: could not read overrides/{src}: {e!r}", file=sys.stderr)
            continue
        if True:
            for r in file_rows:
                n = (r.get("name") or "").strip()
                if not n or n.startswith("#"):
                    continue
                vals = {k: v.strip() for k, v in r.items() if k in NEW_COLUMNS[4:] and v is not None and v.strip() != ""}
                if n in out:
                    raise SystemExit(f"{n} overridden twice ({out[n]['_source']} and {src})")
                out[n] = {"values": vals, "note": (r.get("note") or "").strip(), "_source": src}
    return out


VALUE_COLUMNS = ("handling", "reload_time", "stability", "barrel_deviation")
VALUE_GRID = {"handling": 0.5, "stability": 0.5, "reload_time": 0.001}


def load_weights():
    """weights.csv: name -> (weight, why) for parts whose weight is set by hand (overrides the source sheet)."""
    path = os.path.join(HERE, "weights.csv")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {r["name"].strip(): (r["weight"].strip(), (r.get("why") or "").strip())
                for r in csv.DictReader(f) if (r.get("name") or "").strip()}


def load_values():
    """values/*.csv: name -> {column: value, "why", "_source"} for parts whose values are set by hand.
    Any file there counts; a file needs `name` and any of VALUE_COLUMNS, other columns are ignored.
    A value off the sheet's grid is an error, since writing it would change it."""
    out = {}
    for path in sorted(glob.glob(os.path.join(HERE, "values", "*.csv"))):
        src = os.path.basename(path)
        with open(path, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                n = (r.get("name") or "").strip()
                if not n:
                    continue
                if n in out:
                    raise SystemExit(f"{n} has fixed values twice ({out[n]['_source']} and {src})")
                vals = {k: r[k].strip() for k in VALUE_COLUMNS if (r.get(k) or "").strip() != ""}
                for k, step in VALUE_GRID.items():
                    if k in vals:
                        x = num(vals[k])
                        if x is None or abs(x / step - round(x / step)) > 1e-6:
                            raise SystemExit(f"values/{src}: {n} {k} {vals[k]!r} is not a multiple of {step:g}")
                out[n] = dict(vals, why=(r.get("why") or "").strip(), _source=src)
    return out


def load_weapon_bases():
    path = os.path.join(HERE, "weapon_bases.csv")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {r["name"]: r for r in csv.DictReader(f)}


class Context:
    def __init__(self):
        self.tree = Tree()
        self.meta, self.header, self.rows = read_sheet(SOURCE)
        self.groups, self.item_groups, self.item_weapons, self.parents = slot_groups(self.tree)
        self.items = {}
        for d in self.rows:
            if d["_is_class_row"] or not d.get("name"):
                continue
            a = self.tree.att.get(d["name"]) or {}
            it = {k: num(d.get(k)) for k in ("ergonomics", "weight", "horizontal_recoil", "vertical_recoil",
                                              "magazine_capacity", "barrel_deviation", "bullet_damage",
                                              "bullet_velocity", "buck_barrel_deviation", "fire_rate",
                                              "muzzle_loudness", "price")}
            it.update({
                "name": d["name"], "pretty": d.get("pretty_name", ""), "sheet_class": d["_class"],
                "raw": d, "studio": a, "category": (a.get("category") or ""),
                "attach_type": a.get("attach_type", []),
                "weapons": sorted(self.item_weapons.get(d["name"], ())),
                "groups": sorted(self.item_groups.get(d["name"], ())),
            })
            pr = profiles.row(d["name"])
            if d["_class"] in WEAPON_CLASSES:
                it["family"] = "weapon"
            elif not a and pr:  # not in the tree: the family its profile row is filed under
                it["family"] = pr["_file"][:-4]
            else:
                it["family"] = family({"_class": d["_class"]}, a)
            self.items[d["name"]] = it
        self._class_groups()

    def _class_groups(self):
        """Parts the tree does not know compete with the other unknown parts of their sheet class."""
        by_class = defaultdict(list)
        for n, it in self.items.items():
            if it["family"] != "weapon" and n not in self.tree.att:
                by_class[it["sheet_class"]].append(n)
        for cls, ns in by_class.items():
            gid = f"class:{cls}"
            self.groups[gid] = {"id": gid, "class": cls, "mount_type": None, "rail": False, "required": False,
                                "default": None, "items": sorted(ns), "weapons": [], "parents": [],
                                "only_choice": len(ns) == 1}
            for n in ns:
                self.item_groups[n].add(gid)
                self.items[n]["groups"] = [gid]

    def group_items(self, gid):
        return [self.items[n] for n in self.groups[gid]["items"] if n in self.items]

    def competitors(self, item):
        """Items sharing at least one competing set with `item` (excluding itself)."""
        seen = {}
        for g in item["groups"]:
            for n in self.groups[g]["items"]:
                if n != item["name"] and n in self.items:
                    seen[n] = self.items[n]
        return list(seen.values())


def generate(ctx=None, families=None):
    """Return (ctx, new_values, log). new_values: name -> dict of NEW_COLUMNS[4:] (floats or raw strings).

    Order: weapon bases and family rules (with the reload scope, reload_scope.py), then the lead's
    lean pass (lean.py), then overrides (also through the reload scope).
    """
    import lean

    ctx = ctx or Context()
    overrides = load_overrides()
    fixed = load_values()
    for n in sorted(set(fixed) - set(ctx.items)):
        print(f"warning: values/{fixed[n]['_source']}: {n} is not in the sheet", file=sys.stderr)
    fixed = {n: v for n, v in fixed.items() if n in ctx.items}
    weights = load_weights()
    bases = load_weapon_bases()
    out = {}
    rules_of = {}
    for n, it in ctx.items.items():
        if families and it["family"] not in families:
            continue
        raw = it["raw"]
        vals = {c: raw.get(c, "") for c in OTHER_COLUMNS}
        rule = ""
        if it["family"] == "weapon":
            b = bases.get(n)
            if b:
                for s in NEW_STATS:
                    vals[s] = float(b[s]) if b.get(s, "") != "" else None
                rule = "weapon base: " + (b.get("note") or "")
            else:
                e = raw.get("ergonomics", "")
                for s in NEW_STATS:
                    vals[s] = None if e == "" else (0.0 if s == "reload_time" else num(e))
                rule = "weapon base: copied from ergonomics, reload_time 0 (no weapon_bases.csv row)"
        else:
            res = rules.restat(it, ctx)
            rule = res.pop("_rule", "")
            blank = raw.get("ergonomics", "") == ""
            for s in NEW_STATS:
                v = res.pop(s)
                vals[s] = None if (blank and abs(v) < 1e-9) else v
            vals["_v"] = res.pop("_v", None)
            for k, v in res.items():  # rule modules may also return other columns (with a reason in _rule)
                if k in OTHER_COLUMNS:
                    vals[k] = v
        out[n] = vals
        rules_of[n] = rule

    lean_input = {n: {"handling": v["handling"], "stability": v["stability"]} for n, v in out.items()
                  if ctx.items[n]["family"] != "weapon" and v["handling"] is not None and v["stability"] is not None}
    lean_notes = lean.steepen(ctx, lean_input)  # switched off since round 7 (lean.FAMILIES is empty)
    for n, note in lean_notes.items():
        out[n]["handling"] = lean_input[n]["handling"]
        out[n]["stability"] = lean_input[n]["stability"]
        rules_of[n] += "; " + note
    for n, note in profiles.finalize(ctx, out).items():  # stockless options, once every stock is known
        rules_of[n] += "; " + note

    log = []
    for n, vals in out.items():
        raw = ctx.items[n]["raw"]
        rule = rules_of[n]
        o = overrides.get(n)
        note = ""
        if o:
            for k, v in o["values"].items():
                vals[k] = float(v) if k in NEW_STATS else v
            note = o["note"]
            if vals.get("reload_time"):  # overrides go through the same reload scope as the rules
                pts = {"handling": vals["handling"] or 0.0, "stability": vals["stability"] or 0.0,
                       "reload_points": rules.round_half(rules.points_of(vals["reload_time"]))}
                scope = reload_scope.apply(ctx.items[n], pts, ctx)
                vals["handling"], vals["stability"] = pts["handling"], pts["stability"]
                vals["reload_time"] = pts["reload_time"]
                if scope:
                    note += "; " + scope
            rule = (rule + "; " if rule else "") + f"override ({o['_source']})"
        f = fixed.get(n)
        if f:
            blank = raw.get("ergonomics", "") == ""
            for k in NEW_STATS:
                if k in f:
                    x = float(f[k])
                    if blank and x:
                        print(f"warning: values/{f['_source']}: {n} has blank E but {k} {f[k]}", file=sys.stderr)
                    vals[k] = None if blank and not x else x
            if "barrel_deviation" in f:
                vals["barrel_deviation"] = f["barrel_deviation"]
            note = f["why"]
            rule = f"fixed value (values/{f['_source']})"
        w = weights.get(n)
        if w:
            vals["weight"] = w[0]
            note = (note + "; " if note else "") + w[1]
        for k in OTHER_COLUMNS:
            if str(vals[k]) != str(raw.get(k, "")):
                log.append({"name": n, "column": k, "old": raw.get(k, ""), "new": vals[k], "why": note or rule})
        vals["_rule"] = rule
        vals["_note"] = note
    for n, why in rounding.apply(ctx, out, skip=fixed).items():  # round 8: whole numbers, half points only where needed
        out[n]["_rule"] += "; " + why
        out[n]["_half"] = why
    return ctx, out, log


def stats_table(ctx, out):
    """name -> numeric stats in the new layout (for simulation)."""
    st = {}
    for n, v in out.items():
        st[n] = {c: (num(v[c]) if not isinstance(v[c], float) else v[c]) if v[c] is not None else 0.0 for c in NEW_COLUMNS[4:]}
        st[n] = {c: rnd(c, x) if c in NEW_STATS else x for c, x in st[n].items()}
    return st


def blank_cells():
    """(name, column) of the stat cells the current sheet leaves blank."""
    if not os.path.exists(OUTPUT):
        return set()
    _, _, rows = read_sheet(OUTPUT)
    return {(d["name"], c) for d in rows if d.get("name") for c in NEW_COLUMNS[4:]
            if c not in ("weight", "price") and d.get(c, "") == ""}


def is_zero(text):
    try:
        return float(text) == 0
    except ValueError:
        return False


def write_outputs(ctx, out, log):
    blanks = blank_cells()  # a zero the sheet leaves blank stays blank, so the part does not list the stat
    rows = []
    for d in ctx.rows:
        r = {"id": d.get("id", ""), "class": d.get("class", ""), "name": d.get("name", ""), "pretty_name": d.get("pretty_name", "")}
        if not d["_is_class_row"] and d.get("name"):
            v = out[d["name"]]
            for c in NEW_COLUMNS[4:]:
                r[c] = fmt(v[c], c) if c in NEW_STATS else v[c]
            if r["reload_time"] == "0":  # the sheet leaves it blank (1b4fff7)
                r["reload_time"] = ""
            for c in NEW_COLUMNS[4:]:
                if (d["name"], c) in blanks and is_zero(r[c]):
                    r[c] = ""
        rows.append(r)
    with open(OUTPUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\r\n")
        meta = list(ctx.meta) + [""] * (len(NEW_COLUMNS) - len(ctx.meta))
        w.writerow(meta[: len(NEW_COLUMNS)])
        w.writerow(NEW_COLUMNS)
        for r in rows:
            w.writerow([r.get(c, "") for c in NEW_COLUMNS])
    write_review(ctx, out)
    check_reload_scope(ctx, out)
    write_research_flags(ctx)
    write_half_points(ctx, out)
    with open(os.path.join(HERE, "review", "other_column_changes.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["name", "column", "old", "new", "why"])
        w.writeheader()
        for r in log:
            w.writerow(r)


def write_half_points(ctx, out):
    """review/half_points.csv: every half point left after round-8 rounding, with its reason."""
    rows = []
    for n, v in out.items():
        it = ctx.items[n]
        hs = [v.get("handling"), v.get("stability")]
        if any(x is not None and x % 1 for x in hs):
            rows.append({"family": it["family"], "name": n, "handling": fmt(hs[0], "handling"),
                         "stability": fmt(hs[1], "stability"),
                         "reason": v.get("_half") or ("weapon base row" if it["family"] == "weapon" else "")})
    with open(os.path.join(HERE, "review", "half_points.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["family", "name", "handling", "stability", "reason"])
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["family"], r["name"])))


def review_rows(ctx, out, fam):
    """Rows for one family, grouped by competing set (an item appears once, under its first set)."""
    items = [it for it in ctx.items.values() if it["family"] == fam]
    by_group = defaultdict(list)
    for it in items:
        g = it["groups"][0] if it["groups"] else "(unreachable or not in Studio)"
        by_group[g].append(it)
    rows = []
    for g in sorted(by_group, key=lambda g: (-len(by_group[g]), g)):
        gi = ctx.groups.get(g, {})
        for it in sorted(by_group[g], key=lambda x: (x["weight"], x["name"])):
            v = out[it["name"]]
            pr = profiles.row(it["name"]) or {}
            h, r, s = (rnd(k, v[k]) if v[k] is not None else 0.0 for k in NEW_STATS)
            rows.append({
                "set": g, "set_size": len(gi.get("items", [])), "only_choice": gi.get("only_choice", ""),
                "required": gi.get("required", ""), "name": it["name"], "pretty_name": it["pretty"],
                "category": it["category"], "old_ergo": fmt(it["ergonomics"]),
                "stat_term": round(strength.stat_term(h, r, s), 2), "handling": fmt(h),
                "reload_time": fmt(r, "reload_time"), "reload_pct": f"{r * 100:+.1f}%" if r else "0%",
                "stability": fmt(s),
                "old_strength": round(it["ergonomics"] + strength.other_terms(it["raw"]), 1),
                "new_strength": round(strength.strength(h, r, s, v), 1),
                "weight": it["raw"].get("weight", ""), "h_recoil": v["horizontal_recoil"], "v_recoil": v["vertical_recoil"],
                "price": v["price"], "n_weapons": len(it["weapons"]),
                "profile": profiles.profile_of(it), "role": (pr.get("role") or "") + (" (strong)" if pr.get("role_strength") == "strong" else ""),
                "counterpart": pr.get("counterpart", ""), "confidence": pr.get("confidence", ""), "why": pr.get("why", ""),
                "flags": pr.get("flags", ""), "rule": v["_rule"], "note": v["_note"],
            })
    return rows


def check_reload_scope(ctx, out):
    """Warn about any part whose reload_time is not the value reload_scope.py gives its kind."""
    fixed = load_values()
    for n, v in sorted(out.items()):
        it, rt = ctx.items[n], v["reload_time"] or 0.0
        if it["family"] == "weapon" or n in fixed:
            continue
        want = reload_scope.reload_of(it, ctx)[0] or 0.0
        if abs(rt - want) > 1e-9:
            print(f"warning: {n} holds reload_time {rt:+.3f}, its kind gives {want:+.3f}", file=sys.stderr)


def write_research_flags(ctx):
    """review/research_flags.csv: what the round-7 item review found outside handling and stability
    (other columns, misfiled items, reload and cycling questions), for the team; nothing is changed."""
    rows = []
    for n, r in sorted(profiles.rows().items()):
        if n not in ctx.items:
            continue
        for f in (r.get("flags") or "").split(";"):
            f = f.strip()
            kind = f.split(":", 1)[0]
            if kind in ("other", "reload", "cycling", "misfiled"):
                rows.append({"family": ctx.items[n]["family"], "name": n, "kind": kind,
                             "flag": f.split(":", 1)[1].strip() if ":" in f else f, "counterpart": r.get("counterpart", "")})
    rows.sort(key=lambda r: (r["kind"], r["family"], r["name"]))
    with open(os.path.join(HERE, "review", "research_flags.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["kind", "family", "name", "counterpart", "flag"])
        w.writeheader()
        w.writerows(rows)


def write_review(ctx, out):
    fams = sorted({it["family"] for it in ctx.items.values()})
    for fam in fams:
        rows = review_rows(ctx, out, fam)
        with open(os.path.join(HERE, "review", f"{fam}.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", nargs="*", help="families to print; writes nothing")
    ap.add_argument("--calibrate", action="store_true", help="recompute weapon_bases.csv from anchors")
    ap.add_argument("--floor", action="store_true", help="re-derive the stock-build stability floor, then calibrate")
    ap.add_argument("--write", action="store_true", help="write ../balancing.csv and review/")
    a = ap.parse_args()
    if a.floor:
        import weapons
        weapons.floor()
        return
    if a.calibrate:
        import weapons
        weapons.calibrate()
        return
    ctx, out, log = generate()
    if a.preview is not None:
        fams = a.preview or sorted({it["family"] for it in ctx.items.values()})
        for fam in fams:
            rows = review_rows(ctx, out, fam)
            cur = None
            for r in rows:
                if r["set"] != cur:
                    cur = r["set"]
                    print(f"\n== {cur}  (size {r['set_size']}, required {r['required']}, only {r['only_choice']})")
                print(f"  {r['name'][:58]:58s} E{r['old_ergo']:>5s} -> h{r['handling']:>5s} rt{r['reload_pct']:>6s} s{r['stability']:>5s} term{r['stat_term']:6.1f} w{r['weight']:>5s} rec {r['h_recoil'] or 0}/{r['v_recoil'] or 0}  {r['note'][:60]}")
        return
    if not a.write:
        print("nothing written; pass --write to write ../balancing.csv and review/, or --preview FAMILY")
        return
    write_outputs(ctx, out, log)
    print(f"wrote {OUTPUT}; {len(out)} items; {len(log)} changes outside the three new columns")


if __name__ == "__main__":
    main()
