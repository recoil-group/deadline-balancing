# Deadline balancing guide

This document describes how to reason about balance changes. See [stats.md](stats.md) for stat behavior and units and [ammunition.md](ammunition.md) for ammunition conventions. The root CSVs remain authoritative for the values they define.

## Goals

Balance work should support four goals:

- **Fairness:** no option should dominate its alternatives without a meaningful cost.
- **Variety:** options should create distinct strengths, weaknesses, and use cases.
- **Realism:** real equipment should be the starting point for relative performance.
- **Aesthetics:** realistic and visually coherent builds should be encouraged.

## Comparison scope

Compare an attachment against the alternatives a player can actually choose between it and. Attachments that only fit one weapon do not need to match another weapon's equivalents: FAL handguards sitting far above G3 handguards is not itself a problem. What matters is that interchangeable options compare well.

The exception is aggregate movement. If a whole class shifts in one direction, such as every FAL handguard gaining a few points, that changes the weapon's ceiling and is worth noting as an inter-weapon effect.

## Realism as a starting point

Real-world data sets the **relative** order of options within a class, such as which load is more accurate, faster or more damaging. It does not set absolute numbers. Gameplay can override realism when that is written down and justified; frangible ammunition is the standing example. When an exception is made, note it in the change sheet so it is not "corrected" back later.

Real-world inputs need an honest confidence level. Prefer independent testing over manufacturer claims, surface contradictions between sources, and leave a gap marked as a gap. Do not fill it with a guess. See [ammunition.md](ammunition.md#sourcing-standards-for-research).

## Paying for strength

When an option needs a cost, choose one that players feel but that does not erase the option's identity. For recoil, prefer `vertical_recoil` over `horizontal_recoil`, because horizontal recoil is much harder to control and therefore far more expensive per point. The "super JHP" pattern (best flesh damage, paid for with extra recoil) is the reference example.

## Consistency across a family

When retuning a whole family, such as an ammunition superchange, decide the family's position relative to its neighbors first, and record it. Then tune individual entries inside that envelope. New change sheets should follow the layout and conventions of the most recent comparable sheet and fill every column.

