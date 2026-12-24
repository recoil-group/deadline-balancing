# Deadline ammunition guide

How ammunition is modeled, the conventions used when tuning it, and how real-world data is translated into `calibers.csv` and `balancing.csv` values. Read [stats.md](stats.md) for stat mechanics and [balancing.md](balancing.md) for overall goals. The root CSVs remain authoritative; when this guide and the sheets disagree, check the sheets and fix whichever is wrong.

## Where an ammunition entry lives

Each load has two rows keyed by the same `name`:

- **`calibers.csv`**: projectile behavior: damage curve, body-part multipliers, `velocity_drop`, penetration, suppression, tracer, spread.
- **`balancing.csv`**: the ammo "attachment" stats it adds to the gun: `barrel_deviation`, `bullet_velocity`, recoil, ergonomics, weight, price, and occasionally `bullet_damage` / `fire_rate`.

A per-load change touches both sheets. Superchange workbooks (below) carry both sets of columns in one row for this reason.

## Damage curve

```text
damage(distance) = max(min(a * distance + b, c) * d, 0) * completed bullet_damage multiplier
```

- `a`: slope per stud. It is normally negative, so damage falls with range.
- `b`: intercept, the value of the line at 0 studs.
- `c`: cap. Close-range damage is flat at `c` until the line drops below it.
- `d`: body-part multiplier. Torso `d` is `1`; arm, leg and head use their own `d`.

All four body parts normally share the same `a`, `b` and `c`, so only `d` differs. Distances are in studs. The [ammo damage demo](../demos/ammo-damage/) plots curves from pasted `calibers.csv` rows; put proposed curves into it before porting.

### Body-part multipliers

The head multiplier is set **per caliber** and never varies by projectile type within a caliber. Values as of 0.25.4:

| Caliber group | Head `d` |
| --- | --- |
| 9×19, 9×18, 7.62×25 | 3.5 |
| 10mm, .45 ACP, .40 S&W | 3 |
| .50 AE | 2.8 |
| .44 Magnum | 2.75 |
| .357 Magnum | 2.7 |
| Intermediate and full-power rifle (5.45, 5.56, 5.8, 7.62×39, 7.62×51, 7.62×54R) | 2.5 |
| 12g slug | 2 |

Arm/leg multipliers are set by projectile type, relative to a 0.30 / 0.50 baseline:

| Projectile type | Arm `d` | Leg `d` |
| --- | --- | --- |
| Ball / FMJ (baseline) | 0.30 | 0.50 |
| JHP / expanding (+0.05) | 0.35 | 0.55 |
| AP (−0.05) | 0.25 | 0.45 |
| Tungsten-carbide subcaliber AP (−0.10) | 0.20 | 0.40 |
| "Super JHP" | 0.40 | 0.60 |
| G2 Research RIP (all calibers) | 0.45 | 0.65 |

**Tungsten-carbide AP** (7N39, M995, 7N37, DVC12) takes a double limb penalty on purpose. Otherwise its penetration would make it too strong.

**Super JHP (loose guideline):** the 0.40 / 0.60 tier usually goes to the JHP with the most real-world flesh damage in the caliber. That is not necessarily the best JHP overall, and the load also gets extra recoil to pay for it. Normally only one load per caliber gets it, but a caliber may have more than one when the real-world data supports it (currently `.40 S&W` and `9×18`).

**Hardcast and solid lead** loads (HCFN, WFNGC, flat-nose solids, TC solids) count as ball (0.30 / 0.50). Soft points, polymer-tipped expanding, and solid-copper hollow points (JSP, SP, PTE, XPB) count as expanding (0.35 / 0.55). Every caliber follows this ladder, magnums included.

Outliers in the current sheet. Check these before copying them:

- **`5.56x45_appalachian_mk318_mod0_62gr_sost`** has arm `d` 0.25 instead of 0.30 (Dec 2026). It is tuned to 2HK out to 120 studs from the 7.5" barrel (x0.87), so its cap cannot go below 57.5; the lower arm multiplier keeps torso + arm under 100 on every 5.56 build (highest found: x1.37, limit x1.391).
- **RIP loads** (9×19, .40 S&W, .45 ACP, .50 AE) sit above the super-JHP tier at 0.45 / 0.65. The 9×19 RIP got it first in `changes/9mm-ammo-super.xlsx` to offset its weak torso damage (cap 42), near-zero penetration (0–0.15) and heavy `velocity_drop` (0.75); every RIP was moved to match in Dec 2026, and this is now the rule for all RIP loads, along with +0.15 deviation (see below). The superchange `strength` score ignores limb multipliers, so this buff doesn't show up there.
- The .44 Magnum and .50 AE families got their first full pass on 2026-12-17 (`changes/44mag-ammo-super.xlsx`, `changes/50ae-ammo-super.xlsx`). Super JHPs: `44mag_roosevelt_240gr_center_lock_hp` and `50ae_underworld_300gr_bonded_jhp`. `44mag_phoenix_pest_control_9shot_shotshell` is a pellet load (10x `44mag_9shot_piece`) and is not in the superchange sheet.

### Caliber positioning

Write down where a caliber family sits relative to its neighbors before tuning individual loads. Current intent:

- **7.62×25**: damage noticeably above 9×19 but below .40 S&W, .45 ACP and 10mm, with 9×19-like dropoff.
- **.44 Magnum** (breakpoints with 100 HP; 1.3HK = torso + arm): median 1.3HK about 80 studs at a 1.0 gun multiplier. No bullet load may 1HK the torso at 1.0 (keep torso `c` under 100); at 1.1 the best 1HK is about 45 studs and the best 1.3HK about 200 studs. The shotshell is exempt: 7 of its 10 pellets 1HK within 20 studs.
- **.50 AE**: at 1.0, median 1.3HK about 150 studs and median 1HK about 50 studs; at 1.1, peak 1HK about 100 studs.

Add an entry here whenever a family's relative position is decided, so later superchanges don't drift.

## Penetration

```text
bullet_penetration_ability = stat(bullet_velocity;LOW;HIGH;V_LOW;V_HIGH)
```

The value interpolates linearly from `LOW` at completed velocity `V_LOW` to `HIGH` at `V_HIGH`, and is clamped outside that range. Velocity modifiers from the load, barrel or muzzle therefore change penetration indirectly. Pistol superchanges have used `V_LOW = 500`, `V_HIGH = 2000`. `velocity` itself is normally `stat(bullet_velocity;direct)`.

## Translating real-world data

Real equipment is the starting point for **relative** performance within a caliber. It does not set absolute numbers. The translation rules below are working conventions for ammo rows in `balancing.csv`. They are not engine constants.

| Game stat | Real-world input | Convention |
| --- | --- | --- |
| `barrel_deviation` (ammo row) | Load accuracy / MOA relative to the caliber's baseline load | −0.30 to +0.30 in 0.05 steps; lower is more accurate |
| `bullet_velocity` (ammo row) | Muzzle velocity difference from the caliber's baseline load | −700 to +700; about 1 point per 2 ft/s of real difference |
| `velocity_drop` (calibers) | Velocity retained at about 100 m | Score retention 1–10, then map onto the family's `velocity_drop` range; lower drop is better |
| `damage_*` | Flesh damage | Use only independent gel-test data: cavitation and penetration depth. Do not use manufacturer or seller claims. |
| `suppression` | Supersonic crack and projectile mass | Muzzle blast is roughly constant within a cartridge family; supersonic crack is the real differentiator and is already reflected by velocity |
| Recoil (ammo row) | Recoil impulse relative to the baseline load | Put increases mainly into `vertical_recoil`. Horizontal recoil is worth much more, so spend it sparingly |

Distance reference: about 200 studs ≈ 80–100 m. This is an approximation used when reading real-world downrange data.

Exceptions are fine but should be written down in the sheet. Current examples:

- **Frangibles** are deliberately accurate low-damage rounds in game, although real frangibles are inaccurate and low-damage.
- **Tracers** get a fixed `barrel_deviation` penalty by caliber class: **pistol-caliber tracers +0.15**, **rifle-caliber tracers +0.10**. Exception: `5.8x42_sanxian_dbx10_71gr_tracer_apbt` (AP tracer) stays at +0.05. Shotgun rows flagged `is_tracer` (bean bag, Accutip slug) are not tracers and don't follow this rule.
- **RIP** loads get a fixed `barrel_deviation` of **+0.15** in every caliber, to pay for their 0.45 / 0.65 limb multipliers. `50ae_custom_290gr_rip` has no `balancing.csv` row yet; give it +0.15 when the .50 AE superchange adds one.

Counterintuitive real-world facts that have tripped up past research:

- Tungsten-carbide subcaliber AP projectiles (7N37, M993/M995, DVC12) are **lighter** than standard ball, not heavier. They trade mass for velocity.
- Chinese military tracers use a uniform green tip regardless of core. Do not apply Western or Russian AP/tracer tip schemes.
- A manufacturing variant with no ballistic difference (for example DBP10A versus DBP10) does not warrant a separate entry.

## Sourcing standards for research

- Label every real-world claim by confidence: **Confirmed / Reported / Limited Data / Unconfirmed / No Data**.
- Surface contradictions between sources. Do not resolve them silently.
- If a categorization rests on inference from one documented source and not on independent sourcing, say so next to the value.
- Mark gaps honestly. Accuracy outranks completeness.
- Primary-language sources (Russian, Chinese) are preferred for Russian and Chinese ammunition.

## Superchange sheets

An ammunition "superchange" retunes a whole caliber family in one workbook, such as `changes/10mm-super.xlsx`, `45acp-super.xlsx`, `762x25-ammo-super.xlsx` or `40sv-super.xlsx`. New ones should copy the layout of the latest existing superchange and **fill every column**. Empty cells can overwrite live values when ported.

The standard layout is one Excel table (`AmmoChangeSheet`) with these column groups:

1. **balancing.csv inputs**: `name`, `pretty_name`, and the general stat columns.
2. **calibers.csv damage inputs**: torso `a`/`b`/`c`/`d`, plus arm, leg and head `d`.
3. **Calculated torso damage by range**: the damage formula at fixed distances, plus a weighted damage figure.
4. **calibers.csv traits and penetration inputs**: `velocity_drop`, `suppression`, and the `stat(...)` penetration inputs.
5. **Penetration model**: effective velocity (the weapon base plus the load's `bullet_velocity`) and the interpolated penetration.
6. **Source audit** and **weighted score**: per-stat scores summed into `strength`.

A `Model` sheet holds the assumptions: the reference weapon's base velocity, damage, velocity-drop, suppression and penetration references, the distance weights (which must sum to 100%), and the per-stat weights. `strength` compares loads within the family; it does not measure absolute power. Price is excluded from `strength`.

Validate with a `port.py` dry run. After any edit to a root CSV, run `fix_booleans.py` on it, because the game only accepts lowercase `true`/`false`.
