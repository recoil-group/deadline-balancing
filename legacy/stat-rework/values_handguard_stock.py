"""Bring values/handguard_stock.csv to h + s = 2 E (RULES.md sections 17 and 18), in place.

    python stat-rework/values_handguard_stock.py          # rewrite the file, print what moved
    python stat-rework/values_handguard_stock.py --dry    # print only

Handguards under the section 17 rule are recomputed from it at 2 E: the gun's standard handguard
splits evenly, any other takes stability E_std + 0.4 (E - E_std) and handling the rest, then the
quad-rail, slim and role swings named in its `why`. Every other part keeps its lean: the gap to 2 V
is shared by |h| : |s| (an even 0/0 part splits it evenly). Values are whole points, half points
under |E| 3; an exact half goes to the stat that already led, stability on a tie. V is old E, or
the profile's `value` for a known anomaly. Rows already at 2 V are not touched, so the script can
run again.

Special cases:
- parts at 0/0 with E set on purpose (containers, retainers) stay 0/0;
- mounts and rails on a handling-only profile keep h = E, s = 0, like the mount families whose
  pass is still to come;
- the R700 BDL stock keeps its precision split, h = E / 2;
- stockless options: handling = their gun's handiest real stock chain - 5, stability -20 (-12 on
  shotguns), recomputed from the stocks here. The FRS-15 endplate stays one under the EWS (old E 2
  against 3), and the AGR cap is the Raptor's value less the AGR grip it needs.

A part that another file in values/ holds is dropped from this one, so each part has one source.
Afterwards it checks that no competing set changes order on handling or stability.
"""

import csv
import glob
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import generate  # noqa: E402
import profiles  # noqa: E402
import rounding  # noqa: E402
import rules  # noqa: E402

PATH = os.path.join(HERE, "values", "handguard_stock.csv")
COLUMNS = ["name", "family", "handling", "stability", "barrel_deviation", "old_E", "stat_term", "why"]

HANDLING_ONLY = {"handling", "mount"}
PRECISION = {"rogue_roosevelt_model_700_overmolded_bdl_full_bed_block_stock"}
STATE, SHOTGUN_STATE, MARGIN = -20.0, -12.0, -5.0
# stockless part: (handiest real stock chain on its gun, shotgun)
STOCKLESS = {
    "ews_bufferless_system_ar15_castlenut": (["talvern_m7a1_pdw_base_stock"], False),
    "kalis_scalar_pistol_pqdbl00_qd_sling_swivel": (["kalis_scalar_gen2_late_folding_stock_mount"], False),
    "rsa_sg58_pistol_qd_sling_endplate": (["rsa_metric_para_buffer_tube_adapter", "sb_tactical_vector_brace"], False),
    "hk_mp5_endcap_sling_swivel": (["hk_mp5a3_early_gen_collapsible_stock"], False),
    "mosin_sawn_off_stock": (["mosin_sawn_off_full_stock"], False),
    "r870_earthquake_raptor_pistol_grip": (["r870_sps_polymer_stock"], True),
    "mp133_153_plastic_pistol_grip": (["mp133_153_plastic_stock"], True),
}
HG_RULE = ("Longer/worse", "Shorter/better", "Same worth", "Standard handguard")
HG_SHIFT_S = 0.2  # share of a handguard's difference from the standard that goes to stability
HG_GROUPS = [  # (competing-set id prefixes, the gun's standard handguard, members the tree does not place)
    (("slot:ak_handguard|", "slot:ak_handguard_alt|"), "kazarov_akm_wooden_6p1_sb6_1_lower_handguard",
     ["cugir_pm_md63_wooden_bottom_handguard_alt", "cugir_pm_md63_wooden_sharkfin_bottom_handguard_alt",
      "cugir_pm_md63_wooden_sharkfin_mlok_bottom_handguard_alt"]),
    (("slot:ak_short_handguard|",), "kazarov_aks74u_wooden_6p26_sb6_lower_handguard", []),
    (("slot:ak12_lower_handguard|",), "ak12_std_lower_handguard", []),
    (("slot:hk_g3_handguard|",), "hk_g3_wide_tropical_handguard", []),
    (("slot:hk_mp5_handguard|mp5#",), "hk_mp5_wide_tropical_handguard", []),
    (("slot:hk_mp5_handguard|mp5sd",), "hk_mp5sd_polymer_handguard", []),
    (("slot:kf_416_handguard|",), "kf_416_9i_quad_rail_handguard", []),
    (("slot:m4a1_handguard|",), "hart_m4_std_carbine_plastic_handguard",
     ["hart_xm177_handguard_bottom_part", "ardian_weapons_ar15_model_1_m1curgh_10inch_handguard", "hart_633_doe_handguard"]),
    (("slot:sa58_handguard|",), "rsa_sg58_belgian_style_full_length_handguard",
     ["rsa_sg58_metric_short_quadrail_handguard", "rsa_sg58_metric_long_quadrail_handguard"]),
    (("slot:scar_handguard|",), "ddg_scar_mrex_mk2_mlok_4.25inch_handguard", []),
    (("slot:scalar_handguard|",), "kalis_scalar_mk3_handguard", []),
]
FRS, EWS = "thorsden_frs15_gen3_ar15_endplate", "ews_bufferless_system_ar15_castlenut"
AGR_CAP, AGR_GRIP, RAPTOR = "agr_870_protection_cap", "agr_870_pistol_grip", "r870_earthquake_raptor_pistol_grip"


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def g(x):
    return f"{x:g}" if isinstance(x, float) else x


def to_grid(x, step):
    """Nearest multiple of step; None on an exact tie."""
    lo = math.floor(x / step + 1e-9) * step
    d = x - lo
    if abs(d - step / 2) < 1e-9:
        return None
    return lo if d < step / 2 else lo + step


def rescale(h, s, v, e):
    total = 2 * v
    step = 0.5 if abs(e) < 3 or abs(total - round(total)) > 1e-9 else 1.0
    if abs(h + s - total) < 1e-9 and to_grid(h, step) == h:
        return h, s
    d = total - h - s
    w = abs(h) + abs(s)
    he = h + d * (abs(h) / w if w else 0.5)
    hr = to_grid(he, step)
    if hr is None:  # tie: the odd step goes to the stat that led, stability if neither did
        hr = he + step / 2 if h > s else he - step / 2
    return hr + 0.0, total - hr + 0.0


def handguard_refs(ctx, whys):
    ref = {}
    for prefixes, std, extra in HG_GROUPS:
        ns = set(extra)
        for gid, grp in ctx.groups.items():
            if gid.startswith(prefixes):
                ns.update(grp["items"])
        for n in ns:
            if n in whys and whys[n].startswith(HG_RULE):
                if ref.get(n, std) != std:
                    raise SystemExit(f"{n} is in two handguard groups")
                ref[n] = std
    missing = [n for n, w in whys.items() if w.startswith(HG_RULE) and n not in ref]
    if missing:
        raise SystemExit(f"handguards under the rule without a standard: {missing}")
    return ref


def handguard(e, e_std, why):
    t, ts = 2 * e, 2 * e_std
    s = ts / 2 + HG_SHIFT_S * (t - ts)
    h = t - s
    a = 2.0 if abs(e) >= 6 else 1.0
    if "quad rail" in why:
        h, s = h - a, s + a
    if "slim" in why:
        h, s = h + a, s - a
    if "compact role" in why:
        h, s = h + 3, s - 3
    if "marksman role" in why:
        h, s = h - 3, s + 3
    step = 0.5 if abs(e) < 3 else 1.0
    hr = to_grid(h, step)
    if hr is None:
        hr = h + step / 2 if h > s else h - step / 2
    return hr + 0.0, t - hr + 0.0


def main(dry):
    ctx = generate.Context()
    with open(PATH, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    elsewhere = set()
    for path in glob.glob(os.path.join(HERE, "values", "*.csv")):
        if os.path.abspath(path) != os.path.abspath(PATH):
            with open(path, encoding="utf-8-sig", newline="") as f:
                elsewhere.update(r["name"].strip() for r in csv.DictReader(f))
    for r in rows:
        if r["name"] in elsewhere:
            print(f"dropped, held by another values file: {r['name']}")
    rows = [r for r in rows if r["name"] not in elsewhere]
    ref = handguard_refs(ctx, {r["name"]: r["why"] for r in rows})
    old = {r["name"]: (num(r["handling"]), num(r["stability"])) for r in rows}
    new = dict(old)
    why = {}

    for r in rows:
        n = r["name"]
        h, s = old[n]
        it = ctx.items.get(n)
        if it is None:
            raise SystemExit(f"{n} is not in the sheet")
        if n in STOCKLESS or n in (FRS, AGR_CAP) or it["raw"].get("ergonomics", "") == "":
            continue
        e = it["ergonomics"]
        if h == 0 and s == 0 and e != 0 and r["why"].startswith("Container"):
            continue
        if s == 0 and profiles.profile_of(it) in HANDLING_ONLY:
            continue
        v = num((profiles.row(n) or {}).get("value"))
        v = e if v is None else v
        if n in PRECISION:
            new[n] = (e / 2, 2 * e - e / 2)
        elif n in ref:
            new[n] = handguard(e, ctx.items[ref[n]]["ergonomics"], r["why"])
        else:
            new[n] = rescale(h, s, v, e)

    g_ = rules.restat(ctx.items[AGR_GRIP], ctx)
    grip = (rounding.round_half(g_["handling"]), rounding.round_half(g_["stability"]))
    dev = {r["name"] for r in rows if r["barrel_deviation"]}
    for n, (chain, shotgun) in STOCKLESS.items():
        best = sum(new[m][0] for m in chain)
        new[n] = (best + MARGIN, SHOTGUN_STATE if shotgun else STATE)
        why[n] = (f"No stock: handiest real stock ({' + '.join(chain)} {best:g}) {MARGIN:+g}, stability "
                  f"{new[n][1]:g}{' (shotgun)' if shotgun else ''}" + ("; deviation moved into stability" if n in dev else ""))
    new[FRS] = (new[EWS][0] - 1, STATE)
    why[FRS] = "No stock: one under the EWS as old E (2 against 3), stability -20; deviation moved into stability"
    new[AGR_CAP] = (new[RAPTOR][0] - grip[0], new[RAPTOR][1] - grip[1])
    why[AGR_CAP] = (f"No stock: with the AGR grip ({g(grip[0])}/{g(grip[1])}) the chain is "
                    f"{g(new[RAPTOR][0])}/{g(new[RAPTOR][1])} like the Raptor")

    moved = defaultdict(list)
    for r in rows:
        n = r["name"]
        h, s = new[n]
        r["handling"], r["stability"] = g(h), g(s)
        r["stat_term"] = g(round((h + s) / 2, 2))
        r.pop("new_total", None)
        w = why.get(n, r["why"].replace("1:1: handling kept, stability set so h+s = 1.87 E", "1:1: lean kept, h+s = 2E")
                    .replace("h+s = 1.87 E", "h+s = 2E"))
        if new[n] != old[n] and w.startswith("Unchanged, already 1:1"):
            w = "1:1: lean kept, h+s = 2E" + w[len("Unchanged, already 1:1"):].replace(" within 0.5", "")
        r["why"] = w
        if new[n] != old[n]:
            moved[r["family"]].append((n, old[n], new[n]))

    for fam, ms in sorted(moved.items()):
        print(f"{fam}: {len(ms)} moved")
        for n, a, b in ms:
            print(f"   {n:64s} {g(a[0])}/{g(a[1])} -> {g(b[0])}/{g(b[1])}  (E {g(ctx.items[n]['ergonomics'])})")
    order_check(ctx, old, new)
    if not dry:
        with open(PATH, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


def order_check(ctx, old, new):
    seen = set()
    for gid, grp in ctx.groups.items():
        ns = sorted(n for n in grp["items"] if n in new)
        for i, a in enumerate(ns):
            for b in ns[i + 1:]:
                if (a, b) in seen:
                    continue
                seen.add((a, b))
                for k, stat in enumerate(("handling", "stability")):
                    x, y = old[a][k] - old[b][k], new[a][k] - new[b][k]
                    if x * y < 0:
                        print(f"order: {stat} of {a} against {b} reversed ({gid})")
                    elif (x == 0) != (y == 0):
                        print(f"order: {stat} of {a} and {b} {'tie now' if y == 0 else 'no longer tie'} ({gid})")


if __name__ == "__main__":
    main("--dry" in sys.argv)
