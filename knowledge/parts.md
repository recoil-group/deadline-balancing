# Part types

What each type of part usually trades, and why. These are directions, and `balancing.csv` holds the values. See [balancing.md](balancing.md) for principles and [stats.md](stats.md) for what the stats do.

## Conventions

- **Even is the default.** A part with no particular lean has equal handling and stability.
- **Weapon rows carry the gun's base.** Fixed and default parts are usually zero, with their value on the weapon row, because the player is not choosing them.
- **Mirrored `_alt` twins carry the same values.** They are the same part on the other side.
- **Small penalties on minor parts,** such as lasers and slide parts, are often handling only. They get in the way more than they unsteady the gun.

## Barrels

Longer barrels are worse at both handling and stability, in return for accuracy and velocity. The split is about 40% handling and 60% stability, because weight far forward makes the gun sway. Short barrels are the reverse. Some heavy and match barrels lose mostly handling instead, because they are built for steady shooting.

## Muzzle devices

- **Brakes, compensators and flash hiders** mostly trade recoil against loudness, weight and a little handling.
- **Suppressors** cost mostly stability, as weight at the very front. In return they cut loudness and recoil.
- **Bayonets** are a small cost, mostly handling.

## Handguards

Longer handguards are steadier and less handy. They support the gun further forward but add bulk. Short ones are the reverse.

## Stocks

- **Compact and folding stocks** lean handling. They are quick to shoulder but give less support.
- **Full-size and precision stocks** lean stability, precision stocks the most.
- **Buttpads and cheek risers** are mostly stability, because they improve contact with the shooter.
- **No stock** gives near-best handling and low weight, but wrecks stability and recoil. It is usually not the best handling option, so a real stock still has a reason to exist.

## Pistol grips

Mostly even. Where a gun has many grips, giving each its own job (handling, stability or recoil) makes the choice clearer.

## Foregrips

Angled grips and handstops lean handling. Vertical grips lean stability. Recoil is the third axis, so a grip can be weaker on both and still be the recoil pick.

## Magazines

Magazines have no stability. Smaller than standard reloads faster and handles better. Larger is slower on both, which is the price of the extra rounds. The slot's standard magazine is the reference point for reload time.

Shotgun tube extensions cost mostly handling, not reload time, because shells are loaded one at a time.

## Reload parts

Magwells, releases, catches and charging handles are mostly reload time, sometimes with a little handling. Their job is the reload, so that is where the value goes.

## Sights and optics

- **Iron sights** give a small bonus to both, on one part per sight. The other pieces of the sight are zero, so the bonus is not counted twice.
- **Compact optics** cost little.
- **Scopes** cost mostly handling, because they are bulky and slow to get behind. Magnification is the return.
- **Mounts and risers** are zero or a small cost to both.

## Lasers and lights

A laser's small cost is usually handling only. Most lights cost only weight. Their real benefit is in `lasers.csv` and `flashlights.csv`.

## Receivers, triggers and small parts

Receivers and small parts are usually even and small. Upgraded triggers are often stability only, and some add a little fire rate. Parts that do nothing for the shooter, such as covers and pins, are usually zero apart from weight.

## Pump forends and bolts

These can carry `fire_rate`, because it sets how fast the gun cycles. Faster cycling is strong on a slow gun, and the strength formula does not count it, so look at it separately.

## Ammunition

Usually even and small. Soft-shooting loads get a little of both and harsh loads lose a little of both. See [ammunition.md](ammunition.md).
