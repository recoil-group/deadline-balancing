# Fristadt Oracle: handguard compatibility

This is a working list for whoever sets up the Studio compatibility and incompatibility rules for the Oracle barrels and suppressor. Stats live in `balancing.csv`. This file only covers which AR-15 and AR-9 handguards can physically be used with the Oracle.

Items covered:

- `fristadt_arms_5.56x45_406mm_oracle_barrel` (`m4a1_5.56x45_barrel`)
- `fristadt_arms_9x19_406mm_oracle_barrel` (`mk9_barrel`)
- `fristadt_arms_46cal_oracle_suppressor` (`fristadt_arms_oracle_suppressor`)

## How the Oracle works

- **Barrel:** 16" (406mm), ported, in 5.56x45 and 9x19.
- **Suppressor:** a .46-bore can, about 6.8" long, with a **1.5" outer diameter**. It slides back over the ported end of the barrel, so it adds no length to the gun.

## Fit rule

The can's rear sits about 6.8" back from the muzzle, which puts it roughly **8.5" in front of the upper receiver's front face**. That 8.5" is an estimate.

A handguard works only if one of these is true:

1. **It ends before the can, at about 8.5" or shorter.** The can sits fully in front of the handguard, which is how the in-game render looks.
2. **Its inner diameter is at least about 1.55"**, so the 1.5" can slides inside it with some clearance.

Two other things can block the can:

- **Gas block or front sight base.** The can can't slide over the gas block. On the 5.56 barrel, the gas block (or front sight base) has to sit behind the can's rear, which in practice means a carbine-length gas system. A mid-length front sight base (about 9") or rifle-length one (about 13") blocks the can. Handguards made to end at a mid or rifle front sight base therefore fail rule 1 as well.
- **The AR-9.** The AR-9 is blowback with no gas block, so for the 9x19 barrel only length and inner diameter matter.

Lengths come from the in-game names. Inner diameters (ID) are approximate, about ±0.05".

## Handguards (`m4a1_handguard`)

Key:

- **Yes:** fits.
- **No:** blocked.
- **?:** still needs checking against the in-game model.

### Suppressor-sized inner diameter

| In-game | Length | ID | Oracle |
|---|---|---|---|
| `northpoint_industries_supp_series_sp7m_mlok_handguard` | 7.25" | about 1.67" | Yes |
| `northpoint_industries_supp_series_sp9m_mlok_handguard` | 9.25" | about 1.67" | Yes |
| `northpoint_industries_supp_series_sp10m_mlok_handguard` | 10.5" | about 1.67" | Yes |
| `northpoint_industries_supp_series_sp12m_mlok_handguard` | 12.625" | about 1.67" | Yes |
| `northpoint_industries_supp_series_sp15m_mlok_handguard` | 15" | about 1.67" | Yes |
| `northpoint_industries_supp_series_sp18m_mlok_handguard` | 18" | about 1.67" | Yes. Covers the whole can; the can is inserted and removed through the front. |
| `pac_urx_4_mlok_8.5inch_handguard` | 8.5" | about 1.55" | Yes |
| `pac_urx_4_mlok_10.75inch_handguard` | 10.75" | about 1.55" | Yes (tight) |
| `pac_urx_4_mlok_13inch_handguard` | 13" | about 1.55" | Yes (tight) |
| `pac_urx_4_mlok_14.5inch_handguard` | 14.5" | about 1.55" | Yes (tight) |
| `pac_urx_6_mlok_13inch_handguard` | 13" | ? | Yes (checked against the in-game model) |
| `mk10_rl_handguard` | ? | ? | Yes (checked against the in-game model) |

### Standard free-float (ID about 1.26–1.46")

These fit only if they're about 8.5" or shorter.

| In-game | Length | ID | Oracle |
|---|---|---|---|
| `vallais_mfh_mk16_mlok_urgi_9.3inch` | 9.3" | about 1.26" | No (overlaps by about 0.8") |
| `vallais_mfh_mk16_mlok_urgi_10.5inch` | 10.5" | about 1.26" | No |
| `vallais_mfh_mk16_mlok_urgi_13.5inch` | 13.5" | about 1.26" | No |
| `vallais_mfh_mk16_mlok_urgi_15inch` | 15" | about 1.26" | No |
| `vallais_mfh_mk4_federal_mlok_10inch` | 10" | about 1.35" | No |
| `ad_m4a1_raf_3_9.5_handguard` | 9.5" | about 1.34" | No |
| `ad_m4a1_raf_3_10.5_handguard` | 10.5" | about 1.34" | No |
| `ad_m4a1_raf_3_12.5_handguard` | 12.5" | about 1.34" | No |
| `ad_m4a1_raf_3_13_fsp_handguard` | 13" | about 1.34" | No (also designed around a front sight base) |
| `ad_mk18_raf_2_9.55_handguard` | 9.55" | about 1.3" | No |
| `ad_mk18_fsp_raf_2_9.55_handguard` | 9.55" | about 1.3" | No |
| `ad_m4a1_raf_2_12.25_handguard` | 12.25" | about 1.3" | No |
| `ad_m4a1_fsp_raf_2_12.25_handguard` | 12.25" | about 1.3" | No |
| `novacek_n4_nsr_gen3_handguard_9.15inch` | 9.15" | about 1.35" | No (overlaps by about 0.65") |
| `ardian_weapons_ar15_model_1_m1curgh_10inch_handguard` | 10" | about 1.3" | No |
| `sai_ar15_qd_10inch_handguard` | 10" | ? | No (checked against the in-game model) |
| `sai_ar15_qd_14.5inch_handguard` | 14.5" | ? | No (checked against the in-game model) |
| `calsport_lvoa_s_13.5inch_handguard` | 13.5" | about 1.26" | No |
| `calsport_lvoa_c_16.25inch_handguard` | 16.25" | about 1.26" | No. It covers the muzzle completely. |
| `pac_mre_free_float_ras_rifle_12inch_handguard` | 12" | about 1.3" | No |
| `pac_free_float_ras_medium_long_10.375inch_handguard` | 10.375" | about 1.3" | No |
| `pac_free_float_ras_rifle_12inch_handguard` | 12" | about 1.3" | No |
| `pac_free_float_ras_carbine_7inch_handguard` | 7" | ? | Yes (fits by length) |
| `freedom_arms_builder_series_gen1_7inch_handguard` | 7" | ? | Yes (fits by length) |
| `quix_tacticals_ar15_4inch_ultralight_mlok_freefloat_hg` | 4" | ? | Yes (fits by length) |
| `monstrum_tactical_a_series_free_float_16.5inch_mlok_handguard` | 16.5" | ? | No. It covers the muzzle area. |
| `equinox_ex15_10.5inch_handguard` | 10.5" | ? | ? |
| `stngr_lvnc_10i` | 10" | ? | ? |
| `stngr_hwk_15i` | 15" | ? | ? |
| `monstrum_tactical_a_series_free_float_10inch_mlok_handguard` | 10" | ? | ? |
| `monstrum_tactical_a_series_free_float_12inch_mlok_handguard` | 12" | ? | ? |
| `monstrum_tactical_a_series_free_float_15inch_mlok_handguard` | 15" | ? | ? |
| `freedom_arms_builder_series_gen1_10inch_handguard` | 10" | ? | ? |
| `freedom_arms_builder_series_gen1_12inch_handguard` | 12" | ? | ? |
| `freedom_arms_builder_series_gen1_15inch_handguard` | 15" | ? | ? |

### Drop-in and front-sight-base handguards

| In-game | Gas length | Oracle |
|---|---|---|
| `hart_m4_std_carbine_plastic_handguard` | carbine | Yes on the 9x19 barrel. On the 5.56 it's tight but OK with a carbine front sight base. |
| `magtap_moe_sl_carbine_handguard` | carbine | Yes (same as above) |
| `magtap_moe_sl_mid_handguard` | mid | No (mid front sight base or gas block is in the can's path) |
| `pac_ras_m4a1_handguard` | carbine | Yes |
| `pac_m5_ras_lower_handguard` / `pac_m5_ras_upper_handguard` | rifle | No |
| `usgi_m16a1_triangle_handguard` | rifle | No |
| `hart_a2_std_rifle_plastic_handguard` | rifle | No |
| `hart_607_car15_triangle_7inch_handguard` | carbine | Yes |
| `hart_xm177_handguard_bottom_part`, `hart_xm177e1_slim_plastic_handguard`, `hart_xm177e2_slim_plastic_handguard` | carbine | Yes |
| `hart_633_doe_handguard` (in PR #73, not on `main` yet) | about 7" | Yes |

## Summary for Studio

- **Allow every length:** Northpoint Suppressor Series (all six), PAC URX 4 (all four lengths), PAC URX 6 13" and MK10 RL.
- **Allow (short or carbine-length):**
  - PAC Free Float RAS Carbine 7"
  - Freedom Arms Builder 7"
  - Quix 4"
  - Hart M4 carbine handguard
  - Magtap MOE SL Carbine
  - PAC M4 RAS
  - Hart 607 and the XM177 handguards
  - Hart 633 DOE, once PR #73 merges
- **Block:**
  - every Vallais (MK16, MK4)
  - every AD RAF 2 and RAF 3, including the FSP versions
  - Novacek NSR
  - Ardian Model 1
  - SAI QD 10" and 14.5"
  - Cal Sport LVOA-S / C
  - PAC MRE, and the PAC Free Float RAS Medium Long and Rifle lengths
  - PAC M5 RAS
  - Magtap MOE SL Mid
  - USGI M16A1, Hart M16A2
  - Monstrum 16.5"
- **Needs someone to look at the in-game models:** STRYKR Lvnc / Hwk, Equinox EX15, Monstrum 10 / 12 / 15, Freedom Arms Builder 10 / 12 / 15. Check each in-game model's inner diameter against the 1.5" can. If the model has room for the can, allow it. If its bore is about 1.3" and it's longer than about 8.5", block it.

Studio clipping is the final word. If an in-game model's bore clearly differs from the numbers here, go with the model.
