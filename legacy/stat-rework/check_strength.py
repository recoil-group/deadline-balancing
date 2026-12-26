"""List the parts whose stat term (strength.py) is more than 0.5 away from their old ergonomics.

    python stat-rework/check_strength.py              # every family
    python stat-rework/check_strength.py stock barrel # some families

The comparison is against old E from data/source_balancing.csv, or a values/ row's `old_E_relative`
where it has one (magazines against the slot's default, controls against a plain part). Weapon rows
and blank E are left out. `reason` names the stated special case a part falls under (RULES.md
section 18); a part without one is off the rule. A part that was in line at the 0.5/0.5 weights used
until 22 December 2026, or at the 2% reload rate used until 23 December 2026, and has not been
re-split since is listed as such, not as off the rule.
"""

import csv
import glob
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cycling  # noqa: E402
import profiles  # noqa: E402
import strength  # noqa: E402
from generate import generate, load_values  # noqa: E402

TOLERANCE = 0.5
OLD_SPLIT = "split at the old 0.5/0.5 weights, not re-split yet"
OLD_RELOAD = "priced at the old 2% reload rate, not re-priced yet"
RELOAD_EXCEPTIONS = {  # values/reload.csv parts set off the rule on purpose
    "custom_hart_smg_9x19_50r_extension": "magazine anomaly: old E -45, priced like the 95R drum",
    "9x19_glock_stick_31r_vector": "magazine anomaly: old E +16, set like the Glock 31R",
    "sgm_tactical_saiga308_3r_mag": "magazine cap: stick handling at most +12",
    "sgm_tactical_saiga308_5r_mag": "magazine cap: stick handling at most +12, a step below the 3R",
    "5.56x45_centrefire_mag5100_100r_mag": "magazine floor: drum handling at least -25",
    "custom_hart_smg_9x19_50r_mag": "magazine floor: stick handling at least -12",
    "fst_kosch_9x19_50r_drum_magazine": "magazine order: a pistol drum is worse than the 31R stick",
    "nm_far_polymer_mag_20r": "magazine twins: the two polymer FAL 20R are equal",
    "rsa_sg58_far_metric_polymer_magazine_20r": "magazine twins: the two polymer FAL 20R are equal",
}


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def relative_bases():
    out = {}
    for path in glob.glob(os.path.join(HERE, "values", "*.csv")):
        with open(path, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                x = _f(r.get("old_E_relative"))
                if x is not None:
                    out[r["name"].strip()] = x
    return out


def reason(it, v, fixed, p, e):
    n = it["name"]
    f = fixed.get(n)
    why = (f or {}).get("why", "")
    if p == "stockless" or why.startswith(("No stock", "Obrez")):
        return "stockless: handiest real stock - 5, stability -20 (-12 on shotguns)"
    if n in cycling.PARTS:
        fr, action, _ = cycling.PARTS[n]
        return f"cycling: {fr * 100:+g}% fire_rate priced at {cycling.PRICE[action]:g} E per %"
    vals = [v.get(k) or 0.0 for k in ("handling", "reload_time", "stability")]
    if not any(vals) and e:
        return "E dropped to 0 on purpose (standard control or container)"
    r = profiles.row(n) or {}
    if _f(r.get("value")) is not None:
        return f"known anomaly: profile value {r['value']} instead of E"
    if n in RELOAD_EXCEPTIONS:
        return RELOAD_EXCEPTIONS[n]
    if f:
        return ""
    if p in ("magazine", "reload_only"):
        return f"reload part outside values/, profile {p}"
    return ""


def main(fams):
    ctx, out, _ = generate()
    fixed = load_values()
    rel = relative_bases()
    by_fam = defaultdict(list)
    checked = defaultdict(int)
    for n, v in out.items():
        it = ctx.items[n]
        fam = it["family"]
        if fam == "weapon" or (fams and fam not in fams) or it["raw"].get("ergonomics", "") == "":
            continue
        checked[fam] += 1
        base = rel.get(n)
        e = it["ergonomics"] if base is None else base
        term = strength.stat_term(v.get("handling"), v.get("reload_time"), v.get("stability"))
        if abs(term - e) > TOLERANCE + 1e-9:
            p = profiles.profile_of(it)
            why = reason(it, v, fixed, p, e)
            h, rt, s = (v.get(k) or 0.0 for k in ("handling", "reload_time", "stability"))
            if not why and abs(0.6 * h + 0.4 * s + 0.5 * strength.pct_saved(rt) - e) <= TOLERANCE + 1e-9:
                why = OLD_RELOAD
            if not why and abs(0.5 * (h + s) + 0.5 * strength.pct_saved(rt) - e) <= TOLERANCE + 1e-9:
                why = OLD_SPLIT
            by_fam[fam].append((n, e, term, v, base is not None, why))

    total_off = total_bare = 0
    for fam in sorted(checked):
        rows = sorted(by_fam.get(fam, []), key=lambda x: (bool(x[5]), -abs(x[2] - x[1]), x[0]))
        bare = sum(1 for x in rows if not x[5])
        total_off += len(rows)
        total_bare += bare
        print(f"== {fam}: {len(rows)} of {checked[fam]} off by more than {TOLERANCE:g}, {bare} without a stated reason")
        for n, e, term, v, rel, why in rows:
            h, rt, s = (v.get(k) or 0.0 for k in ("handling", "reload_time", "stability"))
            f = fixed.get(n)
            note = why or "OFF RULE" + (f" (values/{f['_source']}: {f['why']})" if f else "")
            print(f"  {n[:56]:56s} E{e:+6.2f}{'r' if rel else ' '} term{term:+7.2f}  h{h:+6.1f} s{s:+6.1f}"
                  f" rl{strength.pct_saved(rt):+5.1f}%  {note[:100]}")
    print(f"\n{total_off} parts off, {total_bare} without a stated reason ('r': against old_E_relative)")
    print("\n== summary: family, parts checked, within 0.5, off by stated reason")
    for fam in sorted(checked):
        kinds = defaultdict(int)
        for x in by_fam.get(fam, []):
            kinds[x[5].split(":")[0].split(",")[0] if x[5] else "OFF RULE"] += 1
        within = checked[fam] - len(by_fam.get(fam, []))
        print(f"  {fam:12s} {checked[fam]:4d} {within:4d} ({within / checked[fam]:4.0%})  "
              + "; ".join(f"{k} {v}" for k, v in sorted(kinds.items(), key=lambda kv: -kv[1])))


if __name__ == "__main__":
    main(sys.argv[1:])
