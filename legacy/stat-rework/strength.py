"""The one definition of a part's strength, in old ergonomics units (RULES.md section 18).

    strength = 0.6 h + 0.4 s + 0.25 (% reload saved)
               - 20 weight - 0.8 horizontal_recoil - 0.6 vertical_recoil
               - 10 barrel_deviation + 15 bullet_damage + 0.005 bullet_velocity
               - 5 muzzle_loudness

The same formula as the strength column of changes/template.xlsx. Fire rate has no term.

The first three terms are the stat term. A part is in line when its stat term equals its old
ergonomics E. An even part is h = s = E; moving 2 handling to stability buys 3 stability,
and 4% of reload time is worth one old ergonomics point.
"""

HANDLING = 0.6
STABILITY = 0.4
RELOAD = 0.25  # per 1% saved
OTHER_TERMS = {
    "weight": -20.0,
    "horizontal_recoil": -0.8,
    "vertical_recoil": -0.6,
    "barrel_deviation": -10.0,
    "bullet_damage": 15.0,
    "bullet_velocity": 0.005,
    "muzzle_loudness": -5.0,
}


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def pct_saved(reload_time):
    """reload_time is a fraction of the base reload time, lower is better: -0.03 saves 3%."""
    return -100.0 * _f(reload_time)


def stat_term(h, reload_time, s):
    return HANDLING * _f(h) + STABILITY * _f(s) + RELOAD * pct_saved(reload_time)


def other_terms(cols):
    """cols: column -> value (numbers or sheet strings; blank counts as 0)."""
    return sum(k * _f(cols.get(c)) for c, k in OTHER_TERMS.items())


def strength(h, reload_time, s, cols):
    return stat_term(h, reload_time, s) + other_terms(cols)
