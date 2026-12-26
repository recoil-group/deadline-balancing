# Stat reference

What each stat does in the game and how values combine. See [balancing.md](balancing.md) for principles, [parts.md](parts.md) for what each part type trades, and [ammunition.md](ammunition.md) for ammunition conventions.

## How a build adds up

A build starts from the weapon row in `balancing.csv` and adds every attached part. The weapon row carries the gun's own base handling, stability and reload factor.

| Stat | Better | Unit |
| --- | --- | --- |
| `handling` | higher | points, effects read 0 to 100 |
| `stability` | higher | points, effects read 0 to 100, 50 is neutral |
| `reload_time` | lower | fraction: `-0.05` is 5% less time |
| `weight` | lower | Deadline weight units (dw) |
| `horizontal_recoil`, `vertical_recoil` | lower | points |
| `magazine_capacity` | higher | rounds |
| `barrel_deviation`, `buck_barrel_deviation` | lower | dispersion |
| `bullet_damage` | higher | fraction: `0.1` is 10% more damage |
| `bullet_velocity` | higher | studs per second |
| `fire_rate` | usually higher | fraction of base RPM |
| `muzzle_loudness` | lower | fraction, added to a base of 1 |
| `price` | lower | credits |

All of these are sums. An empty attachment cell adds nothing.

Totals can pass 0 or 100 on handling and stability, but the extra has no effect.

Some parts count only in part. They always add their weight, but their other stats are limited:

- **Muzzle devices:** only the last one on the barrel counts.
- **Grips:** only the first counts. A few weapons ignore grip stats entirely.
- **Rail panels:** the first four count.
- **Iron sights:** the first two count. This follows the part's iron sight flag in Studio, not its name.

## Handling

How fast you can use the gun.

- **Aiming in and out.** The setting runs in a straight line from 0.80 s at 0 handling to 0.25 s at 100, on every weapon. One point is 5.5 ms.
- **Switching sights.**
- **Small actions,** such as switching fire mode and checking the magazine. The range is set per weapon.

It does not affect reloads, drawing, sprinting, leaning or changing stance.

## Stability

How steady the gun is when you are not asking it to move.

- **Sway at rest,** aimed and at the hip.
- **Bounce with each step,** aimed and at the hip.
- **Holding breath:** how fast it drains arm stamina, and how much sway is left during the hold.

| Stability | Sway and step bounce | Breath-hold drain | Sway left during a hold |
| --- | --- | --- | --- |
| 0 | 4x | 6/s | 0.5x |
| 25 | 2x | 4.75/s | 0.375x |
| 50 | 1x | 3.5/s | 0.25x |
| 75 | 0.5x | 2.25/s | 0.125x |
| 100 | 0.25x | 1/s | none |

Sway halves every 25 points, so a point matters more on an unsteady gun. The drain also grows by 35% of its starting rate for each second held.

Stability does not affect recoil, turn lag or strafe swing. It also does not reduce the extra sway from an empty arm stamina bar.

## Reload time

```text
reload time = animation length * (1 + weapon row) * (1 + sum of parts)
```

- The parts' sum is limited to between -40% and +60%.
- Parts add to each other, then apply once. `-0.05` and `-0.03` make 8% less time.
- The weapon row is the gun's base factor on its own animation. It is not a bonus or penalty that players see.
- It covers every reload: tactical, empty, quick and shell by shell.

The stats panel shows seconds for the weapon and a percentage for each part.

## Weight

`0.024 dw` is 1 oz, and `1 dw` is about 2.6 lb or 1.18 kg. Magazine weight includes the ammunition.

**The gun in your hands.** 3.2 dw, an ordinary rifle, is the neutral point (`w` is the held weight).

| Effect | Multiplier | Limits |
| --- | --- | --- |
| Draw and holster time | `1 + 0.25 * (w - 3.2)` | 0.85 to 2 |
| Time into and out of a sprint | `1 + 0.2 * (w - 3.2)` | 0.45 to 3 |
| Movement speed while aiming | `1 - 0.1 * (w - 3.2)` | 0.6 to 1.2, never above the unaimed speed |
| Swing when strafing | `1 + 0.2 * (w - 3.2)` | 0.6 to 2 |
| Gun lag when turning, aimed | `exp(0.4 * (w - 3.2))` | 0.6 to 4 |
| Arm stamina drain while aiming | 0.5 at 0.5 dw, up to 1.5 at 7 dw | |

At the hip, turn lag grows in proportion to weight. Launchers skip the draw, holster and sprint multipliers and have their own hip lag. The draw multiplier reaches its lower limit at 2.6 dw, so going lighter does not speed up the draw further.

**Everything you carry.** The total is 5.7 dw for the body and kit, plus all weapons, the knife and throwables.

- Movement speed is `base / (total / 20 + 1)`, in every stance. One dw costs about 3% at a normal load.
- Acceleration falls as the total rises from 6 to 16 dw.
- Sprinting drains stamina in proportion to the total: `0.375 * total` per second at full speed.

Weight does not affect recoil.

## Stamina

Attachments touch stamina only through weight and stability.

- **Sprint stamina** is a bar of 100. Nothing is penalised until the last 40%. From there, movement speed falls to 60% and weapon animation speed to 85% at empty. It recovers at 6.67/s moving, 8.33/s still, and 10/s still while crouched or prone.
- **Arm stamina** is a bar of 60. Aiming drains 2/s times the weight multiplier above, and holding breath adds its own drain. Recovery is 6/s standing and 4.5/s crouched or prone. Low sprint stamina slows the standing rate. An empty bar adds heavy sway and ends a breath hold.

## Recoil

Horizontal recoil is random to either side. Vertical recoil always pushes the same way, so it is easier to pull against. The ratio between the two shapes the direction of each shot's kick.

The average of the two sets the overall strength, through ranges that belong to each weapon. The same numbers can therefore feel different on two guns.

## Accuracy, velocity and damage

- **`barrel_deviation`** sets the size of the shot cone. Loads marked `use_buck_deviation` use `buck_barrel_deviation` instead. The ammunition's `spread_multiplier` scales the cone, and `spread_factor` sets how shots spread inside it.
- **`bullet_velocity`** shortens travel time and reduces drop. Many loads also take their penetration from it.
- **`bullet_damage`** multiplies the ammunition's damage at every distance and body part. The weapon row holds the base, normally 1. Players have 100 health.

## Fire rate

```text
RPM = base RPM * (1 + sum of fire_rate)
```

It also sets bolt and pump cycling speed on manually cycled guns. Base RPM is not in the sheet, and some parts replace it or the fire modes outright.

## Magazine capacity

Rounds held before reloading. Some guns with internal magazines work it out from tube space and shell size instead of the sheet value.

## Muzzle loudness

How loud the gunshot is. The total is limited to between 0.1 and 2, so `-0.2` on a normal gun gives 0.8. Sound assets differ, so equal values can still sound different.

## Ammunition: `calibers.csv`

The selected load supplies the damage curve, spread, velocity loss, penetration and suppression.

- **Damage** falls with distance along a line with a close-range cap, with a multiplier per body part. [ammunition.md](ammunition.md#damage-curve) has the formula.
- **`velocity_drop`** is speed lost in flight. `velocity_loss_limb_pen`, `velocity_loss_ricochet` and `velocity_loss_wallbang` are the fractions lost at each event.
- **`bullet_penetration_ability`** is how much material a shot gets through. Damage falls as it is used up.
- **`suppression`** scales the effect of a near miss, which is stronger the closer the shot passes. `suppression_type` picks the sound.

Optics, lasers, flashlights and bipods have extra values in their own sheets.
