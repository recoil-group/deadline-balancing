# Balancing guide

Overall principles. See [stats.md](stats.md) for what each stat does, [parts.md](parts.md) for part types, and [ammunition.md](ammunition.md) for ammunition. `balancing.csv` holds the values.

## Goals

- **Fairness:** no option should beat its alternatives without a real cost.
- **Variety:** options should have different strengths and uses.
- **Realism:** real equipment is the starting point for how options compare.
- **Aesthetics:** realistic, coherent builds should be worth using.

## Principles

- **Compare parts that share a slot.** They should be about equally strong with different roles, because that is the choice a player makes. Parts on different guns do not need to match. A whole family moving one way still changes the gun, so watch for that.
- **Give strength a cost players notice,** but not one that erases what the part is for.
- **Let the job decide the lean.** A part's shape and purpose say whether it favours handling or stability. Weight already has its own cost, so a heavy part does not need lower handling just for being heavy.
- **Prefer vertical recoil when adding recoil as a cost.** Horizontal recoil is harder to control, so each point hurts more.
- **Use realism for order, not size.** Real data says which option is lighter or more accurate. The numbers can bend for gameplay.
- **Do not balance with price.** Expensive parts can be slightly better, but price does not offset strength in a match.
- **Prefer simple numbers.** Whole points are easier to read and compare. A half point is useful when it keeps two parts apart.

## Strength formula

A rough total for comparing parts in the same slot:

```text
strength = 0.6 * handling + 0.4 * stability + 0.25 * (% reload time saved)
         - 20 * weight - 0.8 * horizontal_recoil - 0.6 * vertical_recoil
         - 10 * barrel_deviation + 15 * bullet_damage
         + 0.005 * bullet_velocity - 5 * muzzle_loudness
```

The unit is one point of the old `ergonomics` stat. An even part with 5 handling and 5 stability is worth 5.

- 2 handling trades for 3 stability.
- 4% reload time saved is one point. In the sheet that is `-0.04`.
- 0.05 dw is one point.
- Fire rate, magazine capacity, buckshot deviation and price have no term, so judge those separately.

`changes/template.xlsx` has the formula in its `strength` column.

This is a default guide, not a law. Hand-tuned parts may sit off it. Specialty parts, picked for one job, may be worth less overall because the player only wants that one thing. The formula also does not see stacking limits, or that a point matters more on some guns than others.

Old ergonomics values per part are in `data/source_balancing.csv`. The retired tooling is in `legacy/stat-rework/`.
