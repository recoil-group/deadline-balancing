# AGENTS.md

## Project Context

This public repo is Deadline's balancing/data workspace. It contains game CSVs, focused change sheets, generated changelogs/diffs, and balancing-team tools.

Read `README.md` before working in this repository. It documents the available scripts, their usage, and the repository's common workflows.

This is not the main game source repo. When available, sibling `../deadline` is a roblox-ts project whose `src/` compiles to `out/`, which Rojo syncs into Studio. Read `../deadline/AGENTS.md` or `../deadline/CLAUDE.md` before working there.

A connected Roblox Studio place may contain attachment, weapon, and other game data that is not represented in this repo or the main source repo.

The root balancing CSVs are authoritative for the stats and fields they define; in particular, `balancing.csv` is the master sheet for general attachment stats. They are not complete definitions: inspect Studio for the additional weapon and attachment data, and consult `../deadline` for how CSV and Studio data are applied at runtime.

## Repo Map

- `README.md`: quick overview and local script usage.
- `knowledge/balancing.md`: balancing goals and design priorities. Read before proposing or reviewing balance changes.
- `knowledge/stats.md`: balance-facing stat behavior, units, formulas, and interactions. Read when a task changes or compares stats.
- `knowledge/parts.md`: what each part type trades and why, plus standing conventions. Read before setting part stats.
- `knowledge/ammunition.md`: damage-curve formula, head/limb multiplier conventions, real-world-to-stat translation, sourcing standards, and superchange sheet layout. Read before any ammunition or caliber work.
- `balancing.csv`: primary attachment stats sheet and source of truth, edited directly. Nothing generates it.
- `testing.csv`: testing/dev import sheet; ignore unless specifically asked to use it.
- Root CSVs loaded into Studio include `calibers.csv`, `optics.csv`, `lasers.csv`, `flashlights.csv`, `camo.csv`, `tape.csv`, and `progression.csv`.
- `changes/`: focused one-time change sheets, usually paired `.csv` and `.xlsx`. The `.xlsx` files are the human-editing source of truth; `.csv` is simply a temporary file for porting.
- `archive/`: historical balancing CSVs for changelog generation.
- `changelogs/` and `diffs/`: generated Markdown changelog outputs.
- `demos/`: small HTML balancing visualizations/tools.
- `data/`: inputs for the review site (`demos/review/`). `source_balancing.csv` is the only record of each part's old ergonomics value.
- `legacy/stat-rework/`: retired generator for the ergonomics split, reference only. Never run it.
- `renames.csv`: running `old_name,new_name` rename list, applied by
  `rename.py`. Append renames there instead of editing name cells by hand.

## Git Workflow

- Prefer working directly on `main` unless the user specifies a different branch or workflow.

## Balancing Repo Notes

- `.357 Magnum` ammo rows in `balancing.csv` intentionally have `bullet_velocity` set +100 studs/s above their realism-derived values, as a balancing buff, except the subsonic `357mag_hsm_magnuforce_230gr_lfn_subsonic`, which stays at its realism value. Do not "fix" them back toward realism unless the user asks.
- `name` is the primary key used to match items across CSVs and Studio.
- `fire_rate`, `bullet_damage`, `muzzle_loudness` are fractional modifiers applied to base weapon or ammo stats. so `0.1` damage means increase damage by 10% of the gun's base damage.
- The scripts use `utf-8-sig` CSV handling. This standard should apply to all CSVs.
- The game only accepts lowercase `true`/`false` in the root CSVs (`calibers.csv`, `balancing.csv`, etc.). Excel round-trips uppercase booleans to `TRUE`/`FALSE`; after editing in Excel, run `python fix_booleans.py <file>.csv` to lowercase them before the sheet is imported.
- Empty cells in change sheets are significant: `port.py` can overwrite target cells with empty strings.
- For CSV work, check `git status --short` and potentially sample the first three lines (`sed -n '1,3p' <file>.csv` or `Get-Content <file>.csv -TotalCount 3`).

## Change Sheet Tools

- `inspect_xlsx.py` provides a read-only, agent-oriented view of workbook structure and content. Formula results are saved Excel caches whose freshness is unknown; the script does not recalculate formulas.
- A dry run of `port.py` is the authoritative validation and mechanical diff for a proposed port.
- Prefer these textual tools over spreadsheet rendering unless the task depends on visual layout, formatting, charts, or other appearance details.
- Running `port.py` without `--dry-run` writes the changes. Do so only when the user asks to port them.
- A row with a blank `name` is usually intentional, not a missing name. Authors add combination or reference rows.

## Renames

When the user gives `old_name -> new_name` pairs or asks for renames:

- Append the pairs to `renames.csv`.
- Apply them with `rename.py`, which rewrites only the `name` column; leave `pretty_name` alone. `README.md` documents its usage.
- Grep the old names and pass every ROOT level sheet keyed by them (ignore /changes).
- Never touch names in `archive/`, including the `*-renamed.csv` files.
- Dry run first: the script applies the whole list, so rows beyond the requested pairs are sheets that missed an earlier rename. Report those and any `!` collisions.

## Related Source and Studio Context

The general data flow is:

```text
balancing.csv -> imported csv_stats -> stats keyed by name -> completed item build
calibers.csv  -> imported csv_calibers -> caliber data -> selected ammunition properties
...other root csvs
```

Useful balance-related source landmarks in `../deadline` include:

- `src/shared/module/namespace/AttachmentStatsData.ts`: loads general, optic, laser, and flashlight CSV data.
- `src/shared/module/namespace/CaliberManifest.ts`: loads caliber/ammunition data and resolves referenced projectile/shell assets.
- `src/shared/class/ItemBuild/`: build traversal, compatibility, attachment handling, and final stats. Start with `BuildConfig.ts`, `ItemBuild.ts`, `module/count_stats.ts`, and `module/attach_accessories.ts`.
- `src/shared/framework/core/manifest/AttachmentManifest.ts`: associates registered attachments with their CSV stats and Studio definitions.
- `src/shared/framework/core/manifest/item/framework_properties_manifest.ts`: associates item definitions with base CSV stats.

Studio data conventions:

- Weapons live under `ReplicatedStorage.data.item.<category>.<weapon>`.
  - `properties` defines intrinsic weapon behavior outside the general CSV, such as base RPM and fire modes, operation and magazine types, animations and sounds, procedural handling, and mappings from completed stats to concrete gameplay values.
  - `defaults` defines the stock nested attachment build. Changing it can change the stock weapon's completed stats and behavior without changing the weapon's own CSV row.
  - `model`, `offsets`, and `player_offsets` define geometry and presentation; named parts and attachment points can also affect behavior.
- Attachment definitions live under `ServerStorage.attachment_data`. Each attachment is a root `ModuleScript` whose returned table can define its type, display data, compatibility, nested mount map, default children, incompatibilities, and `global_flags`.
  - A child `runtime_properties` module defines category-specific behavior not represented by ordinary general stats, such as an ammo caliber selection, optic behavior, magazine display behavior, or muzzle particle and flash-hider behavior.
  - A child `property_patch` module can replace portions of the weapon's intrinsic `properties`, including RPM, fire modes, recoil mappings, animations, operation type, or magazine type. Check it when a conversion changes more than its visible CSV deltas suggest.
  - A child `attributes` module generally defines selectable appearance or configuration data. Verify its consumer before assuming it is gameplay-neutral.
- Current source assigns weapon base stats from the CSV row matching the weapon name and replaces an attachment's inline `stats` with the CSV row matching the attachment name. Treat inline Studio `stats` as legacy or non-authoritative unless current source shows a different path.

Other useful Studio landmarks include:

- `ReplicatedStorage.data.csv`: imported, chunked copies of the root CSVs.
- `ServerScriptService.ext-util.attachment-management`: Studio-side attachment import/export and maintenance utilities.

## Roblox Studio MCP

Studio MCP is read-only by default. Use inspection/search/read tools; do not mutate Studio or start/stop Play unless the user explicitly requests a change, command, or test run.

The MCP server is configured in `~/.codex/config.toml`.

On macOS:

```toml
[mcp_servers.Roblox_Studio]
command = "/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP"
```

On Windows:

```toml
[mcp_servers.Roblox_Studio]
command = 'cmd.exe'
args = ['/c', '%LOCALAPPDATA%\Roblox\mcp.bat']
startup_timeout_sec = 30
```

The connected Studio most likely has place ID `7452050927`, though other Deadline places are possible. Confirm the active instance before relying on it.

In Studio, start with the narrowest relevant service/folder and inspect an Instance before reading its script. Large broad tree dumps are slow and noisy.

## Superthread MCP

Superthread hosts the balancing team's task tracking. Treat it as read-only by default, as with Studio.

- Work happens on board `Deadline Balancing (im so sorry)` (id `5`) in space `balancing` (id `2`). Assume it and skip `space_list` and `board_list` discovery.
- Lists as of 2026-08-08: `refactor-specific` (31), `Backlog` (25), `doing` (27), `under review` (26), `cancelled` (29), and version-named completed columns such as `0.25.3` (28) and `0.25.4` (33). Each release adds a completed column, so re-read `board_get` rather than trusting these ids. Assume the latest release column is the active one.
- Names resolve per call: pass `list_id: "doing"` directly instead of looking up ids first.
- `find_tasks` for filtered discovery, `task_list` to enumerate a known board or list, `search` only for text spanning pages, comments, and notes.
- `getMe` and `getTeamMembers` are deprecated aliases for `member_me` and `member_list`.
- `content` is an HTML fragment; image-only cards carry everything in `<st-image>` tags, so no prose does not mean empty.
- Tasks name people by opaque `user_id`. Resolve actual names and info through `member_list`.

## Other Notes

- Keep private source code, server-only implementation details, credentials, unreleased content, and proprietary Studio data out of this public repo unless the user explicitly requests publication.
- Avoid explicit copyright and trademark references, to avoid legal trouble. In PR titles and descriptions, commit messages, issues, and committed docs, refer to items only by their in-game names (`name` and `pretty_name`). Don't name the real-world manufacturers, products, or trademarks that in-game items are based on, and don't link to their product pages. Real-world specs can still guide balancing ("realism" in `knowledge/balancing.md`). Keep the real-world source mapping in chat or private notes, and describe the stats themselves in the repo.
