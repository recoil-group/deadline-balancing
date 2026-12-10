# Fristadt Oracle: handguard compatibility

This is a working list for whoever sets up the Studio compatibility and incompatibility rules for the Oracle barrels and suppressor. Stats live in `balancing.csv`. This file only covers which AR-15 and AR-9 handguards can physically be used with the Oracle.

Items covered:

- `fristadt_arms_5.56x45_406mm_oracle_barrel` (`m4a1_5.56x45_barrel`)
- `fristadt_arms_9x19_406mm_oracle_barrel` (`mk9_barrel`)
- `fristadt_arms_46cal_oracle_suppressor` (`fristadt_arms_oracle_suppressor`)

## Real-life reference

The Oracle is the Angstadt Arms **Prophet** (Charlotte, NC). Source: <https://angstadtarms.com/prophet/>

| | Prophet | In-game Oracle |
|---|---|---|
| Barrel | one-piece ported 16.1" barrel, offered in 5.56 / .300 BLK / 9mm | 16" (406mm), 5.56 and 9x19 |
| Suppressor | 6.78" long, 6.89 oz, .46 bore, Grade 5 titanium | outer diameter **1.5"** |
| Mounting | "BarrelThrough": the can slides back over the ported barrel and adds no length. 1.375x24 HUB, removable | |

Angstadt doesn't publish a handguard compatibility list. It does sell its own "Suppressor Series" M-LOK handguards.

## Fit rule

The can slides back over the end of the barrel, so its rear sits about 6.8" back from the muzzle.

- The barrel is 16.1", measured from the bolt face, so the can's rear is about 9.3" from the bolt face.
- The barrel extension sits about 0.75" inside the receiver (an estimate), so the can's rear is roughly **8.5" in front of the upper receiver's front face**.

A handguard works only if one of these is true:

1. **It ends before the can, at about 8.5" or shorter.** The can sits fully in front of the handguard, which is how the in-game render looks.
2. **Its inner diameter is at least about 1.55"**, so the 1.5" can slides inside it with some clearance.

Two other things can block the can:

- **Gas block or front sight base.** The can can't slide over the gas block. On the 5.56 barrel, the gas block (or front sight base) has to sit behind the can's rear, which in practice means a carbine-length gas system. A mid-length front sight base (about 9") or rifle-length one (about 13") blocks the can. Handguards made to end at a mid or rifle front sight base therefore fail rule 1 as well.
- **The AR-9.** The AR-9 is blowback with no gas block, so for the 9x19 barrel only length and inner diameter matter.

Everything else below follows from those two numbers. Lengths come from the in-game names. Inner diameters (ID) come from retailer listings, not manufacturer drawings, so treat them as about ±0.05".

## Handguards (`m4a1_handguard`)

Key:

- **Yes:** fits.
- **No:** blocked.
- **Short only:** only the short lengths fit.
- **?:** unverified.

### Suppressor-sized inner diameter

| In-game | Real-life | Length | ID | Oracle |
|---|---|---|---|---|
| `northpoint_industries_supp_series_sp7m_mlok_handguard` | Midwest Industries SP7M Suppressor Series | 7.25" | 1.67" (some listings 1.75") | Yes |
| `northpoint_industries_supp_series_sp9m_mlok_handguard` | Midwest Industries SP9M | 9.25" | 1.67" | Yes |
| `northpoint_industries_supp_series_sp10m_mlok_handguard` | Midwest Industries SP10M | 10.5" | 1.67" | Yes |
| `northpoint_industries_supp_series_sp12m_mlok_handguard` | Midwest Industries SP12M | 12.625" | 1.67" | Yes |
| `northpoint_industries_supp_series_sp15m_mlok_handguard` | Midwest Industries SP15M | 15" | 1.67" | Yes |
| `northpoint_industries_supp_series_sp18m_mlok_handguard` | Midwest Industries SP18M | 18" | 1.67" | Yes. Covers the whole can; the can is inserted and removed through the front. |
| `pac_urx_4_mlok_8.5inch_handguard` | KAC URX 4 8.5" | 8.5" | 1.55" | Yes (fits by length as well) |
| `pac_urx_4_mlok_10.75inch_handguard` | KAC URX 4 10.75" | 10.75" | 1.55" | Yes, about 0.05" clearance |
| `pac_urx_4_mlok_13inch_handguard` | KAC URX 4 13" | 13" | 1.55" | Yes, about 0.05" clearance |
| `pac_urx_4_mlok_14.5inch_handguard` | KAC URX 4 14.5" | 14.5" | 1.55" (assumed same family) | Yes, about 0.05" clearance |
| `pac_urx_6_mlok_13inch_handguard` | KAC URX 6 13" (unclear which real product this is) | 13" | ? | Yes (checked against the in-game model) |

### Standard free-float (ID about 1.26–1.46")

These fit only if they're about 8.5" or shorter.

| In-game | Real-life | Length | ID | Oracle |
|---|---|---|---|---|
| `vallais_mfh_mk16_mlok_urgi_9.3inch` | Geissele MK16 9.3" | 9.3" | 1.26" | No (overlaps by about 0.8") |
| `vallais_mfh_mk16_mlok_urgi_10.5inch` | Geissele MK16 10.5" | 10.5" | 1.26" | No |
| `vallais_mfh_mk16_mlok_urgi_13.5inch` | Geissele MK16 13.5" | 13.5" | 1.26" | No |
| `vallais_mfh_mk16_mlok_urgi_15inch` | Geissele MK16 15" | 15" | 1.26" | No |
| `vallais_mfh_mk4_federal_mlok_10inch` | Geissele MK4 10" | 10" | 1.35" | No |
| `ad_m4a1_raf_3_9.5_handguard` | Daniel Defense RIS III 9.5" | 9.5" | 1.34" | No |
| `ad_m4a1_raf_3_10.5_handguard` | Daniel Defense RIS III 10.5" | 10.5" | 1.34" | No |
| `ad_m4a1_raf_3_12.5_handguard` | Daniel Defense RIS III 12.5" | 12.5" | 1.34" | No |
| `ad_m4a1_raf_3_13_fsp_handguard` | Daniel Defense RIS III 13" FSP | 13" | 1.34" | No (also designed around a front sight base) |
| `ad_mk18_raf_2_9.55_handguard` | Daniel Defense MK18 RIS II | 9.55" | about 1.3" (unverified) | No |
| `ad_mk18_fsp_raf_2_9.55_handguard` | Daniel Defense MK18 RIS II FSP | 9.55" | about 1.3" | No |
| `ad_m4a1_raf_2_12.25_handguard` | Daniel Defense M4A1 RIS II 12.25" | 12.25" | about 1.3" | No |
| `ad_m4a1_fsp_raf_2_12.25_handguard` | Daniel Defense M4A1 RIS II 12.25" FSP | 12.25" | about 1.3" | No |
| `novacek_n4_nsr_gen3_handguard_9.15inch` | Noveske NSR (3rd gen) 9" | 9.15" | 1.35" | No (overlaps by about 0.65"). The 4th-gen NSR is 1.46", still too small. |
| `ardian_weapons_ar15_model_1_m1curgh_10inch_handguard` | Radian Model 1 10" | 10" | about 1.3" (one Q&A answer) | No |
| `sai_ar15_qd_10inch_handguard` | Salient Arms QD rail 10" | 10" | ? | No (checked against the in-game model) |
| `sai_ar15_qd_14.5inch_handguard` | Salient Arms QD rail 14.5" | 14.5" | ? | No (checked against the in-game model) |
| `calsport_lvoa_s_13.5inch_handguard` | War Sport LVOA-S | 13.5" | about 1.26" (32mm) | No |
| `calsport_lvoa_c_16.25inch_handguard` | War Sport LVOA-C | 16.25" | about 1.26" | No. It covers the muzzle completely. |
| `pac_mre_free_float_ras_rifle_12inch_handguard` | KAC MRE 12" (with front filler tube) | 12" | ? (about 1.3") | No |
| `pac_free_float_ras_medium_long_10.375inch_handguard` | KAC Free Float RAS 10.375" | 10.375" | ? (about 1.3") | No |
| `pac_free_float_ras_rifle_12inch_handguard` | KAC Free Float RAS 12" | 12" | ? (about 1.3") | No |
| `pac_free_float_ras_carbine_7inch_handguard` | KAC Free Float RAS Carbine 7" | 7" | ? | Yes (fits by length) |
| `equinox_ex15_10.5inch_handguard` | unknown | 10.5" | ? | Probably no |
| `stngr_lvnc_10i` | unknown (maybe Strike Industries) | 10" | ? | ? Strike Rail is 1.57", which would fit; other SI rails don't |
| `stngr_hwk_15i` | unknown | 15" | ? | ? |
| `monstrum_tactical_a_series_free_float_10inch_mlok_handguard` | Monstrum Tactical A Series 10" | 10" | ? (budget rails are about 1.32") | Probably no |
| `monstrum_tactical_a_series_free_float_12inch_mlok_handguard` | Monstrum Tactical A Series 12" | 12" | ? | Probably no |
| `monstrum_tactical_a_series_free_float_15inch_mlok_handguard` | Monstrum Tactical A Series 15" | 15" | ? | Probably no |
| `monstrum_tactical_a_series_free_float_16.5inch_mlok_handguard` | Monstrum Tactical A Series 16.5" | 16.5" | ? | No. It covers the muzzle area. |
| `freedom_arms_builder_series_gen1_7inch_handguard` | unknown "Builder Series" | 7" | ? | Yes (fits by length) |
| `freedom_arms_builder_series_gen1_10inch_handguard` | same family | 10" | ? | Probably no |
| `freedom_arms_builder_series_gen1_12inch_handguard` | same family | 12" | ? | Probably no |
| `freedom_arms_builder_series_gen1_15inch_handguard` | same family | 15" | ? | Probably no |
| `quix_tacticals_ar15_4inch_ultralight_mlok_freefloat_hg` | unknown 4" ultralight | 4" | ? | Yes (fits by length) |
| `mk10_rl_handguard` | unknown (MK10 RL) | ? | ? | Yes (checked against the in-game model) |

### Drop-in and front-sight-base handguards

| In-game | Real-life | Length / gas | Oracle |
|---|---|---|---|
| `hart_m4_std_carbine_plastic_handguard` | Colt M4 carbine handguard | about 7", carbine | Yes on the 9x19 barrel. On the 5.56 it's tight but OK with a carbine front sight base. |
| `magtap_moe_sl_carbine_handguard` | Magpul MOE SL Carbine | carbine | Yes (same as above) |
| `magtap_moe_sl_mid_handguard` | Magpul MOE SL Mid | mid | No (mid front sight base or gas block is in the can's path) |
| `pac_ras_m4a1_handguard` | KAC M4 RAS (carbine) | carbine | Yes (same as Colt M4) |
| `pac_m5_ras_lower_handguard` / `pac_m5_ras_upper_handguard` | KAC M5 RAS 11.5" | rifle front sight base | No |
| `usgi_m16a1_triangle_handguard` | USGI M16A1 triangle | rifle | No |
| `hart_a2_std_rifle_plastic_handguard` | Colt M16A2 rifle handguard | rifle | No |
| `hart_607_car15_triangle_7inch_handguard` | Colt 607 / CAR-15 7" | carbine | Yes |
| `hart_xm177_handguard_bottom_part`, `hart_xm177e1_slim_plastic_handguard`, `hart_xm177e2_slim_plastic_handguard` | Colt XM177 / E1 / E2 | carbine | Yes |
| `hart_633_doe_handguard` (in PR #73, not on `main` yet) | Colt 633 DOE | about 7" | Yes (9x19 only, which is the 633's caliber anyway) |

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
  - Every Vallais / Geissele (MK16, MK4)
  - Every AD / Daniel Defense RIS II and RIS III, including the FSP versions
  - Noveske NSR
  - SAI QD 10" and 14.5"
  - Radian Model 1
  - War Sport LVOA-S / C
  - PAC MRE, and the PAC Free Float RAS Medium Long and Rifle lengths
  - PAC M5 RAS
  - Magtap MOE SL Mid
  - USGI M16A1, Colt M16A2
  - Monstrum 16.5"
- **Needs someone to look at the in-game models:** STRYKR Lvnc / Hwk, Equinox EX15, Monstrum 10 / 12 / 15, Freedom Arms Builder 10 / 12 / 15. Check each in-game model's inner diameter against the 1.5" can. If the model has room for the can, allow it. If it's a standard about 1.3" bore longer than about 8.5", block it.

These checks are done against real-life dimensions. The in-game models don't always match them exactly, so Studio clipping is the final word. If a model's bore clearly differs from its real counterpart, go with the model.

## Sources

- Angstadt Arms Prophet: <https://angstadtarms.com/prophet/>
- Geissele MK16 ID 1.26": <https://www.opticsplanet.com/geissele-mk16-super-m-lok-13-5in-modular-rail.html>, <https://www.primaryarms.com/geissele-automatics-super-modular-rail-mk16-m-lok-handguard-black-9.3in>
- Geissele MK4 / Noveske NSR ID 1.35" (4th-gen NSR 1.46"): <https://www.rainierarms.com/geissele-super-modular-rail-mk4-m-lok-black>, <https://www.eurooptic.com/noveske-nsr-9-n4-3rd-gen-skinny-9-black-anodize-m-lok-rail-05000565-05000565-noveske>, <https://www.eurooptic.com/noveske-n4-4th-gen-nsr-975-skinny-975-black-anodized-m-lok-rail-05002591-05002591-noveske>
- Daniel Defense RIS III ID 1.34": <https://www.rifleconfigurator.com/catalog/handguards/dd-ris-iii-125>, <https://ar15discounts.com/products/daniel-defense-ris-iii-ar-15-handguard>
- KAC URX 4 ID 1.55": <https://www.rainierarms.com/knight-s-armament-urx-4-m-lok-handguard-10-75/>, <https://www.cheaperthandirt.com/knights-armament-company-ar-15-urx-4-free-float-forend-13-keymod-aluminum-black-30736/FC-819064011200.html>
- Midwest Industries Suppressor Series ID 1.67" / 1.75": <https://www.primaryarms.com/midwest-industries-9in-suppressor-series-m-lok-handguard>, <https://www.brownells.com/gun-parts/rifle-parts/rifle-handguards-parts/sp-series-handguards-m-lok/>
- War Sport LVOA about 32mm: <https://support.krytac.com/hc/en-us/articles/8361634523419-Handguard-Inner-Diameter-Measurements>, <https://support.kriss-usa.com/hc/en-us/articles/9240555471003-DMK22-Silencer-Suppressor-Compatibility>
- Radian Model 1 about 1.3": <https://www.opticsplanet.com/questions/questions-radian-weapons-model-1-upper-receiver-hand-guard-set.html>
- Strike Industries Strike Rail 1.57": <https://www.primaryarms.com/strike-industries-strike-rail-m-lok-handguard-black-7>
