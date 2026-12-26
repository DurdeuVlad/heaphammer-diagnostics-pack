# Decision.md

Durable decision log. Newest first. Status values: `decided`, `open`, `superseded`.

## Implementation addendum: 2026-12-26 (packs for 26.1.2 and 26.3, pack 1.2.0)

- **Decision:** add `packs/26.1.2/` and `packs/26.3/` with the unchanged D-003 mod
  set. HeapHammer has released for both since 1.3.1.
- **All six mods have a CurseForge file for both versions**, so nothing is left
  out. Spark has only beta files there. File IDs, 26.1.2 then 26.3: HeapHammer
  10604428 and 10604441, Spark 10143612 (one file for both), Lithium 8533267 and
  10135971, FerriteCore 7806040 (one file for both), Krypton 7963175 and 9015661,
  Fabric API 10272765 and 10406630.
- **Krypton stays in.** A HeapHammer 1.3.1 test had listed it as not starting on
  26.1.2 inside a large pack of popular mods. In this pack Krypton 0.3.0 starts,
  and real players can join (receipts in Testing.md).
- **Fabric Loader 0.19.5** for both: Lithium 0.26.6 for 26.3 refuses anything
  older, and 1.21.1 already uses it.
- **Java 25.** Mojang's version files ask for it on both. The CurseForge app has
  Java 25 since its release 1.296 ("Added Java 25 support to the app in
  preparation for the upcoming Minecraft version"). The import through the app
  itself was not tried.
- **The four older packs stay at 1.1.1.** Nothing in them changed, and a new upload
  would offer their users an update with no content.

## Implementation addendum: 2026-12-20 (drop 1.19.2 and 1.21.4)

- **Decision:** remove `packs/1.19.2/` and `packs/1.21.4/`. The pack now ships
  1.16.5, 1.18.2, 1.20.1 and 1.21.1, partly reversing the M3 expansion.
- **Why:** HeapHammer stopped releasing for 1.19.2 and 1.21.4 after 1.1.0 (its
  releases follow LTS lines: 1.21.1, 1.20.1, 1.18.2, 1.16.5 on Fabric). On
  2026-12-20 CurseForge's live HeapHammer file list (1.1.1 onwards) had no file
  for either version, so those packs could only pin a dead, never-fixed jar.
  The pack is not published anywhere yet, so no server loses an update path.
- **Revisit if:** HeapHammer ships new Fabric jars for 1.19.2 or 1.21.4. Restore
  the directories from git history, run `scripts/update-heaphammer.sh`, and add
  the versions back to the "Pack checks" boot matrix.

## Implementation addendum: 2026-12-20 (HeapHammer pins moved off 1.0.0, LF line endings, CI)

- **Why:** every pack still pinned HeapHammer 1.0.0. The 1.21.1 pin was
  `heaphammer-1.0.0-MC1.21.1-Fabric-NeoForge.jar`, the jar that crashes the
  server on startup (HeapHammer issue #53, missing mixin package). The
  1.16.5 1.0.0 jar also needed slf4j on the classpath (Testing.md caveat).
- **Change:** 1.16.5, 1.18.2, 1.20.1 and 1.21.1 now pin the HeapHammer 1.2.1
  Fabric files from CurseForge (file IDs 9068046, 9068050, 9068048, 9068057;
  each pinned sha1 equals the matching GitHub release asset of v1.2.1). Still a
  single CurseForge source per mod, as in the M2-2 addendum. The 1.2.1 Fabric
  1.16.5 jar still does not bundle slf4j-api, so the 1.16.5 pack still fails
  to boot (Testing.md caveat); the fix belongs in HeapHammer.
- **2026-12-21: moved to HeapHammer 1.2.2** (CurseForge file IDs 10500052,
  10500042, 10500046, 10500059 for 1.16.5, 1.18.2, 1.20.1, 1.21.1), which
  bundles slf4j on 1.16.5 (heaphammer#169) and fixes seven workload bugs.
- **2026-12-21: moved to HeapHammer 1.2.3, pack version 1.0.1** (CurseForge file
  IDs 10500773, 10500778, 10500775, 10500786 for 1.16.5, 1.18.2, 1.20.1,
  1.21.1). 1.2.2 and older Fabric 1.16.5/1.18.2/1.20.1 jars asked Mixin for
  JAVA_21 and crashed on Java 17, which is what the CurseForge app launches
  1.18.2 and 1.20.1 with. Found by the new Java 17 boot jobs; fixed in
  heaphammer#177-#179. CurseForge gets 1.18.2, 1.20.1 and 1.21.1 only: the app
  launches 1.16.5 on Java 8, which HeapHammer (Java 17 bytecode) cannot run.
- **2026-12-21: moved to HeapHammer 1.2.4, pack version 1.0.2** (CurseForge file
  IDs 10505737, 10505740, 10505745, 10505758 for 1.16.5, 1.18.2, 1.20.1,
  1.21.1). 1.2.4 makes `--explicit-gc=true` collect before each heap sample
  (heaphammer#184); before, large heaps reported false SUSPICIOUS verdicts.
- **2026-12-22: moved to HeapHammer 1.3.0, pack version 1.1.0** (CurseForge file
  IDs 10525286, 10525289, 10525291, 10525306 for 1.16.5, 1.18.2, 1.20.1,
  1.21.1). The 1.16.5 jar is now Java 8 bytecode, so the CurseForge app (Java 8
  for 1.16.5) can start it: CI boots 1.16.5 on Java 8 and CurseForge gets all
  four versions. The boot job also runs `/hh run chunks` and needs a verdict,
  because a jar that starts can still have a broken workload (HeapHammer 1.2.4
  on 1.16.5 crashed the server on `/hh run entities`).
- **2026-12-26: moved to HeapHammer 1.3.1, pack version 1.1.1** (CurseForge file
  IDs 10604429, 10604435, 10604426, 10604460 for 1.16.5, 1.18.2, 1.20.1,
  1.21.1). 1.3.1 stops the login test from reporting a clean server as
  SUSPICIOUS and makes LuckPerms `heaphammer.*` permissions count on Fabric.
  1.3.1 also runs on Minecraft 26.1.2 and 26.3; packs for those versions are not
  part of this change.
- **1.20.1 Fabric Loader 0.15.11 -> 0.16.10.** The pinned Fabric API
  0.92.12+1.20.1 requires loader >=0.16.10; the earlier boot receipt used
  loader 0.19.5 from the local server fixture, so the mismatch with `pack.toml`
  was never exercised. Found by the new CI boot job.
- **No 1.2.1 exists for 1.19.2 or 1.21.4.** HeapHammer limited its releases to
  LTS lines after 1.1.0, and CurseForge's live file list starts at 1.1.1 and
  has no 1.19.2 or 1.21.4 file. Those two packs were dropped (addendum above).
- **index.toml hashes were computed over CRLF files.** The committed index
  hashes matched the `.pw.toml` files only with Windows CRLF line endings, so
  an install from the LF files GitHub serves would fail hash verification.
  `.gitattributes` now forces LF for `*.toml`, and every index was rebuilt.
- **Staleness guard:** `.github/workflows/pack-checks.yml` fails when any pack
  pins an older HeapHammer than the newest release for its MC version
  (`scripts/check_heaphammer_pins.py`, checked on every PR and weekly on main),
  and boots a real dedicated server per pack, installed from CurseForge through
  packwiz-installer (`scripts/boot-smoke.sh`). `.github/workflows/update-heaphammer.yml`
  runs `packwiz update heaphammer` weekly or on demand and opens a PR.

## Implementation addendum — 2026-09-09 (M3: expand to 6 Fabric versions)

- **D-004 superseded.** The pack now targets 6 Fabric MC versions instead of
  only 1.21.1: 1.16.5, 1.18.2, 1.19.2, 1.20.1, 1.21.1, 1.21.4. HeapHammer
  itself has branches for 8 MC versions (1.7.10, 1.12.2, 1.16.5, 1.18.2,
  1.19.2, 1.20.1, 1.21.1, 1.21.4); the two Forge-only versions (1.7.10,
  1.12.2) are excluded because the optimizer set (Lithium, Krypton,
  FerriteCore) is Fabric-only and D-003 mandates that set intact.
- **Repo restructured.** Each version's pack lives in `packs/<version>/`
  with its own `pack.toml`, `index.toml`, and `mods/` directory. The
  root-level docs (Decision.md, README.md, Testing.md, etc.) are no longer
  indexed in any pack — they are repo documentation, not modpack content.
- **D-003 intact.** All 5 requested mods (HeapHammer, Spark, Lithium,
  FerriteCore, Krypton) plus Fabric API are present in all 6 packs. No
  mod was substituted or removed. Per-version mod versions were resolved
  by `packwiz curseforge add` with auto game-version detection from
  `pack.toml`; the resolved versions are recorded in each
  `packs/<version>/mods/*.pw.toml`.
- **Java runtime:** 1.16.5–1.20.1 require Java 17 (HeapHammer's
  `gradle.properties` declares Java 17 for those branches, even for
  1.16.5 which originally shipped on Java 8). 1.21.1 and 1.21.4 require
  Java 21. Server admins must install the correct Java runtime for their
  target version.
- **Fabric Loader versions:** 1.16.5–1.20.1 use Fabric Loader 0.15.11
  (HeapHammer's declared minimum for those branches). 1.21.1 uses 0.19.5;
  1.21.4 uses 0.16.10.
- **Empirical verification pending.** The 1.21.1 pack was already
  verified during M1. The 5 new packs have hash-consistency verification
  only (all mod hashes match index.toml, all index hashes match pack.toml).
  Server-boot and soak-test verification for the 5 new packs is the next
  step before M2 publication.

## Implementation addendum — 2026-09-09 (M2-2: re-source all six mods to CurseForge)

- HeapHammer was approved on CurseForge
  (https://www.curseforge.com/minecraft/mc-mods/heaphammer) after M1, which
  unblocks a CurseForge re-pin. All six mods (HeapHammer, Spark, Lithium,
  FerriteCore, Krypton, Fabric API) were re-pinned from their original
  sources (HeapHammer: GitHub release; the other five: Modrinth) to
  CurseForge using `packwiz curseforge add <slug>`. Every `mods/*.pw.toml`
  now carries `[update.curseforge]` with a project-id and file-id.
- **Why:** `packwiz curseforge export` only emits CurseForge project/file
  IDs for mods whose `.pw.toml` carries `[update.curseforge]` metadata;
  every other mod is bundled as a JAR override, and CurseForge moderation
  rejects packs that bundle mods which are themselves available on
  CurseForge as overrides. With the previous sources (5 Modrinth + 1
  GitHub), the CurseForge export could not pass moderation.
- **Open decision resolved (option a chosen):** issue #2 posed a choice
  between (a) re-pinning all six mods to CurseForge as the single source,
  or (b) keeping Modrinth as the download source for the five and adding a
  parallel `[update.curseforge]` section to each (dual-source). Option (a)
  was chosen: a single CurseForge source per mod. Rationale: packwiz does
  not support dual `[update.modrinth]` + `[update.curseforge]` sections in
  one `.pw.toml` cleanly, and D-005 mandates a single source of truth.
  Option (a) keeps the CurseForge export clean (all six mods referenced by
  project/file ID, zero mod JARs in `overrides/`) at the cost of the
  Modrinth export bundling all six mods as JARs (Modrinth accepts this; the
  pack author's license responsibility is already covered by M2-1's
  LGPL-3.0-only + per-mod licenses). This tradeoff is acceptable because
  the CurseForge moderation constraint is the binding one; Modrinth has no
  equivalent "must reference by ID" rule.
- **HeapHammer jar filename:** the CurseForge file is named
  `heaphammer-1.0.0-MC1.21.1-Fabric-NeoForge.jar` (a Fabric+NeoForge
  universal build) rather than the GitHub release's Fabric-only
  `heaphammer-1.21.1-1.0.0.jar`. Both are the same 1.0.0 / MC 1.21.1
  release; the version target (Fabric 1.21.1, Loader 0.19.5) is unchanged.
- **No mod substituted or removed:** the five requested mods (HeapHammer,
  Spark, Lithium, FerriteCore, Krypton) and the Fabric API platform
  dependency are all still present at the same versions. No requested mod
  was swapped for an alternative (D-003 optimizer set intact) and the
  version target is unchanged (D-004).
- **Open follow-up unchanged:** the open "swap HeapHammer to its Modrinth
  source once approved" follow-up below remains open and is not closed by
  this re-sourcing — HeapHammer is still not approved on Modrinth.

## Implementation addendum — 2026-09-09 (Fabric runtime compatibility)

- The first disposable-server boot failed before any mod could load because
  the scaffold's Fabric Loader 0.16.9 is below HeapHammer 1.0.0's declared
  minimum of 0.19.5. The same log showed that HeapHammer and Spark require
  Fabric API modules that were not present in the five standalone mod pins.
- The pack therefore targets Fabric Loader 0.19.5 and pins Fabric API
  0.116.17+1.21.1 as a platform dependency. Fabric API is not a sixth
  user-facing feature mod and no requested mod was substituted or removed;
  this is the minimum dependency correction required for the declared five
  mods to load on Fabric 1.21.1.

## Implementation addendum — 2026-09-09

- The live Modrinth API and packwiz both returned no project for `heaphammer`.
  The exact Fabric 1.21.1 `heaphammer-1.21.1-1.0.0.jar` release asset is
  therefore pinned with packwiz's native GitHub source support instead of
  substituting a different mod or version. The four optimizer/profiler pins
  remain Modrinth-sourced.

## Open follow-up: swap HeapHammer to its Modrinth source once approved

- **Status:** open, blocked on external moderation
- **Context:** HeapHammer was submitted to Modrinth on 2026-09-09 and is
  "Under review" — that's why it 404s from the public API today (see
  addendum above). This is expected, not a bug in either project.
- **Action once approved:** re-pin with
  `packwiz modrinth add heaphammer` (removing the GitHub-source pin first,
  `packwiz remove heaphammer` if packwiz requires that), confirm the
  resolved version matches the same `1.21.1-1.0.0` release, `packwiz refresh`,
  and update README.md's mod table/build commands back to a plain Modrinth
  add. Not urgent — the GitHub-source pin works correctly in the meantime and
  is not a degraded fallback, just a different (equally valid) packwiz
  source type.
- **Owner:** dwurdy — check HeapHammer's Modrinth project status
  periodically; not something this repo can detect on its own.

---

## D-005: Distribution format is packwiz, not a raw CurseForge/Modrinth manifest.zip

- **Status:** decided
- **Context:** Modpacks can ship as a CurseForge `manifest.json` export, a
  Modrinth `.mrpack`, or a packwiz `pack.toml` project that generates both.
- **Alternatives considered:** hand-maintained manifest.json per platform
  (rejected — two sources of truth, easy to drift); MultiMC instance export
  only (rejected — not portable to a dedicated server install).
- **Rationale:** packwiz stores the pack as git-friendly TOML, matches how
  the sibling HeapHammer repo is already version-controlled, and exports to
  both CurseForge and Modrinth formats from one source.
- **Consequences:** contributors need the `packwiz` CLI; there is a small
  learning curve versus editing a manifest.json by hand.
- **Revisit if:** packwiz stops being maintained, or CurseForge/Modrinth
  publishing workflows diverge enough that a single source stops being
  practical.

## D-004: Version target for v0.1.0 is Fabric 1.21.1 only

- **Status:** superseded (2026-09-09 — see M3 addendum above; pack now
  targets 6 Fabric versions: 1.16.5, 1.18.2, 1.19.2, 1.20.1, 1.21.1, 1.21.4)
- **Context:** HeapHammer itself ships 8 version/loader combinations (Forge
  1.7.10/1.12.2; Fabric 1.16.5–1.21.4; Fabric+NeoForge 1.21.1). A diagnostics
  pack could target any subset.
- **Alternatives considered:** matching all 8 HeapHammer targets at launch
  (rejected — Fabric has by far the deepest current optimizer ecosystem;
  spreading v0.1.0 across 8 targets means 8x the compatibility maintenance
  before the concept is even validated); NeoForge 1.21.1 as the primary
  target instead of Fabric (rejected — Fabric's Lithium/FerriteCore/Krypton
  are the canonical, most-downloaded versions of these optimizers; NeoForge
  equivalents are secondary ports).
- **Rationale:** 1.21.1 is HeapHammer's own primary dev target
  (`gradle.properties: minecraft_version=1.21.1`), so it needs no extra
  cross-version validation work on the HeapHammer side.
- **Consequences:** server admins on other versions/loaders aren't served by
  v0.1.0.
- **Revisit if:** v0.1.0 gets real usage and a NeoForge 1.21.1 variant
  becomes worth the added maintenance (the HeapHammer jar already supports
  it).

## D-003: Optimizer set is Lithium + FerriteCore + Krypton only — Starlight and C2ME excluded

- **Status:** decided
- **Context:** Fabric's optimizer ecosystem also includes Starlight/Moonrise
  (lighting engine rewrite) and C2ME (parallel chunk loading), both
  legitimate, widely-used mods.
- **Alternatives considered:** including Starlight and C2ME for a more
  "complete" optimization story (rejected for v0.1.0).
- **Rationale:** Starlight and C2ME touch more invasive internals (lighting,
  chunk-loading concurrency) than Lithium/FerriteCore/Krypton's
  behavior-preserving rewrites. Since this pack's core value is HeapHammer's
  memory readings, an optimizer bug that muddies those readings would
  undermine the pack's own reason to exist.
- **Consequences:** the pack doesn't offer the maximum possible TPS/worldgen
  speed improvement available on Fabric.
- **Revisit if:** Starlight/Moonrise or C2ME build a longer track record of
  stability with HeapHammer specifically (tested empirically, not assumed).

## D-002: Pack scope is diagnostics-only — no admin/QoL/builder mods

- **Status:** decided
- **Context:** Comparable existing packs ("Server Essentials",
  "Server Essential Mods") bundle optimizers alongside permission mods
  (LuckPerms), teleport commands, builder tools (WorldEdit, Litematica), and
  QoL content.
- **Alternatives considered:** building a broader "everyday server toolkit"
  pack that also happens to include HeapHammer (rejected).
- **Rationale:** broadening scope dilutes the pitch ("run a soak test with a
  profiler underneath") into "yet another general server pack," which is a
  crowded space this project has no differentiation in. The differentiated
  niche is diagnostics, not administration.
- **Consequences:** admins wanting permissions/builder tools need a separate
  pack or manual install alongside this one.
- **Revisit if:** user feedback specifically asks for it and it doesn't
  compromise the diagnostics framing.

## D-001: Pack concept is "profiler + tested optimizers", not a leak-bait/repro pack

- **Status:** decided (supersedes an earlier direction)
- **Context:** The original idea explored was a pack that intentionally
  bundles known leak-prone mod categories (minimap/land-claim, entity
  tracking, tech mods with poor cleanup) to demonstrate HeapHammer catching
  real leaks.
- **Alternatives considered:** the leak-bait/repro pack (superseded).
- **Rationale:** the user explicitly redirected: "we pack heaphammer with
  profilers and tested optimisers" instead. A repro pack requires ongoing
  curation of which third-party mods currently leak (a moving target as
  those mods get fixed or replace their maintainers); a profiler+optimizer
  pack is stable and positions HeapHammer as part of a "server health"
  toolkit instead of a bug museum.
- **Consequences:** none — this is the current, active direction.
- **Revisit if:** not currently anticipated.

## D-006: Pack license = LGPL-3.0-only (2026-09-09)

- **Status:** decided.
- **Decision:** The pack's own packwiz metadata (`pack.toml`) declares
  `license = "LGPL-3.0-only"`, matching the sibling HeapHammer project's
  posture.
- **Rationale:** The pack is a thin wrapper of metadata over
  independently-licensed mods. LGPL-3.0-only aligns with HeapHammer (the
  primary mod this pack exists to distribute) and is accepted by both
  CurseForge and Modrinth as a valid modpack license.
- **Bundled mods retain their own licenses:** This license covers only
  the pack composition and metadata (the `pack.toml`, `index.toml`, and
  `mods/*.pw.toml` files). The bundled third-party mods are NOT
  re-licensed by this pack:
  - HeapHammer: LGPL-3.0
  - Spark: Apache License 2.0
  - Lithium: LGPL-3.0
  - FerriteCore: LGPL-3.0
  - Krypton: Apache License 2.0
  - Fabric API: Apache 2.0
- **Consequences:** both platforms accept the pack submission; the
  `license` field is present in all 6 `pack.toml` files (1.16.5, 1.18.2,
  1.19.2, 1.20.1, 1.21.1, 1.21.4).
- **Revisit if:** the maintainer chooses a different license posture
  for the pack metadata.

## Open questions (not yet decided)

- Whether this pack becomes eligible for/joins the CurseForge Server
  Affiliation Program (that program currently only supports Modpacks, not
  Mods — this pack being a modpack is what would make HeapHammer-adjacent
  affiliation possible, but no decision to opt in has been made).
