# Testing.md

Status: M1 complete (2026-09-09, 1.21.1 verified). M3 multi-version
expansion complete — all 6 packs verified by empirical server boot
(2026-09-09). Steps 1–3 passed empirically on a disposable Fabric 1.21.1
server; the final soak test produced both a HeapHammer verdict and a
Spark profile URL. All 6 versions (1.16.5, 1.18.2, 1.19.2, 1.20.1, 1.21.1,
1.21.4) have been boot-verified under Java 21.

Test strategy for M1 in [Milestones.md](Milestones.md). This project has no
application code to unit-test — "testing" here means proving the pack
resolves, boots, and actually produces the workflow it promises, on a real
server. Do not claim any step below is done without having run the actual
command and read its output; do not infer a PASS from reading the config.

## Pre-requisites

- packwiz CLI installed. The current official build has no `version` command
  or `--version` flag; `packwiz version` and `packwiz --version` were both
  run and rejected as unsupported. CLI availability was instead verified by
  `packwiz --help` and the successful mod-resolution commands below.
- A Java runtime available for the target version:
  - Java 21 (Eclipse Temurin 21.0.12) for all 6 versions.
  - HeapHammer's mixin configuration requests `JAVA_21` compatibility on
    all branches, including 1.16.5, 1.18.2, 1.19.2, and 1.20.1. Earlier
    attempts to boot 1.20.1 with Java 17 failed with
    `The requested compatibility level JAVA_21 could not be set. Level is
    not supported by the active JRE`. All versions were therefore
    verified under Java 21.
  - Update 2026-12-22: HeapHammer 1.3.0 needs only Java 8 on 1.16.5, 17 on
    1.18.2 and 1.20.1, and 21 on 1.21.1. CI boots those combinations.
- Network access to CurseForge (packwiz resolves mods from there). A
  CurseForge API key may be required for some `packwiz curseforge` operations
  per the packwiz docs; the add commands below were verified to resolve
  without one for these six projects.

## Step 1 — Mod resolution

Run, from the repo root:

```bash
packwiz curseforge add heaphammer
packwiz curseforge add spark
packwiz curseforge add lithium
packwiz curseforge add ferritecore
packwiz curseforge add krypton
packwiz curseforge add fabric-api
```

**Pass condition:** all five requested-mod commands exit 0 and `index.toml`
plus five `mods/*.pw.toml` files are created/updated with real hashes. Any
required platform dependency is pinned as an additional metadata file.

**Observed implementation notes (2026-09-09, M1):** The existing scaffold did
not contain `index.toml`; the current packwiz build also refuses `modrinth
add` and `refresh` until that index exists, so an empty sha256 index was
initialized before the add commands. `packwiz modrinth add heaphammer`
returned `no projects found`; the Modrinth API also returned 404 for
`heaphammer` and no search hits. The exact Fabric 1.21.1 jar was therefore
added with `packwiz github add DurdeuVlad/heaphammer` using a release asset
regex. The four Modrinth commands exited 0; `ferrite-core` resolved as
written (the downloaded filename is `ferritecore-7.0.3-fabric.jar`). The first
boot also proved that the published HeapHammer jar requires Fabric API, so
`packwiz modrinth add fabric-api` was run and resolved to
`fabric-api-0.116.17+1.21.1.jar` as a platform dependency.

**Observed implementation notes (2026-09-09, M2-2 re-sourcing):** HeapHammer
was subsequently approved on CurseForge
(https://www.curseforge.com/minecraft/mc-mods/heaphammer), unblocking a
CurseForge re-pin. All six mods were re-pinned from their original sources
(HeapHammer: GitHub; the other five: Modrinth) to CurseForge using the
commands above, so `packwiz curseforge export` references every mod by
project/file ID instead of bundling it as a JAR override (CurseForge
moderation rejects packs that bundle CurseForge-available mods as
overrides). The CurseForge file for HeapHammer is named
`heaphammer-1.0.0-MC1.21.1-Fabric-NeoForge.jar` (a Fabric+NeoForge universal
build) rather than the GitHub release's Fabric-only
`heaphammer-1.21.1-1.0.0.jar`; both are the same 1.0.0 / MC 1.21.1 release,
the version target is unchanged, and no requested mod was substituted or
removed. The re-sourcing approach (single CurseForge source for both exports,
rather than dual CurseForge+Modrinth update sections) and its tradeoff
(Modrinth export bundles the five CurseForge-sourced mods as JARs, losing
Modrinth update-tracking for them) is recorded in Decision.md. The open
Decision.md follow-up to re-pin HeapHammer to Modrinth once approved remains
open and is not closed by this re-sourcing.

**Fail condition and what to do:** if a slug in README.md doesn't resolve
(e.g. `ferritecore` vs `ferrite-core` across platforms), that is expected —
correct the slug in both `README.md` and the command actually used, note the
correction in [Decision.md](Decision.md) as a small addendum
(not a full D-entry — a one-line "corrected slug X to Y, source: packwiz
output" is enough), and continue. Do not silently drop a mod because its
slug didn't match on the first try.

## Step 2 — Server boot test

1. Serve the pack with `packwiz serve` and install it into the disposable
   server with `packwiz-installer-bootstrap` using the local `pack.toml` URL.
   This is the standard packwiz server-install path selected for M1; the
   exact commands and observed result are recorded below.
2. Boot a vanilla Fabric 1.21.1 server with the resolved mods installed and
   `eula.txt` accepted.
3. Watch the log to `Done (...)! For help, type "help"` with no mod-loading
   exceptions, no missing-dependency errors, and no crash.

**Pass condition:** clean boot, server reaches the "Done" line, and
`/hh doctor` plus `/spark profiler start` are recognized and produce their
respective mod output.

**Observed implementation notes (2026-09-09):** The selected install path was:

```text
.\.packwiz-tools\bin\packwiz.exe serve --port 19090 --refresh=false
java -jar ..\tools\packwiz-installer-bootstrap.jar -g -s server http://127.0.0.1:19090/pack.toml
```

The installer exited 0 and downloaded all five requested mod JARs plus Fabric
API into `.m1-server/fresh-0195`. The first boot against the scaffold's
Fabric Loader 0.16.9 failed with `Mod resolution failed`: HeapHammer required
Fabric Loader `>=0.19.5` and Fabric API was missing. That exact failure is
recorded in Decision.md; no requested mod was replaced. After pinning Loader
0.19.5 and Fabric API, the clean boot log reported `Loading 49 mods`, listed
HeapHammer, Spark, Lithium, FerriteCore, and Krypton, and reached
`Done (1.282s)! For help, type "help"` with no mod-loading exception. The
server process exited 0 after the verification session.

**Fail condition:** if the server crashes or a mod fails to load, capture
the exact log line and file it as an issue in this repo (not silently patch
around it) — per the mod-set decisions in Decision.md D-003, do not
substitute a different optimizer without going through the same reasoning
recorded there.

## Step 3 — Soak-test workflow verification

As a server operator (op level 2+) or from console, in order:

```
/hh doctor
/spark profiler start
/hh run chunks --iterations=5 --batch=10 --radius=8 --strategy=spiral
/spark profiler stop
/hh report show last
```

**Pass condition:**
- `/hh doctor` reports server readiness with no blocking errors.
- The stress cycle completes (HeapHammer's own tick-budget guarantees this
  won't hang or lag the server — see the HeapHammer repo's `AGENTS.md` §3.3
  if this is violated, since that would be a HeapHammer bug, not a pack
  bug).
- `/hh report show last` prints a verdict (PASS / PASS (plateau) /
  SUSPICIOUS) with a slope and R² value.
- `/spark profiler stop` produces a `spark.lucko.me` URL with a flame graph
  covering the same time window as the HeapHammer run.

**This is the actual product being shipped** — a verdict *and* a profile for
the same window, in one session, with no mods outside this pack installed.
If either half is missing (no verdict, or no profile), M1 is not done
regardless of whether Steps 1–2 passed.

**Observed implementation notes (2026-09-09):** From the server console, the
commands were run in the documented order (console syntax omits the leading
`/`). `/hh doctor` reported `Server status: READY` and 841 loaded chunks. The
chunk run completed as `hh-20260909-084845-5612`; `/hh report show last`
reported `Status: COMPLETED | Verdict: PASS`, slope `-2.29 MB/cycle`, and
`R² = 0.02`. Spark reported `Profiler stopped & upload complete!` and emitted
the profile URL [https://spark.lucko.me/1P5tmAZSNn](https://spark.lucko.me/1P5tmAZSNn),
which returned HTTP 200 when checked from the same network.

## What is explicitly NOT required for M1

- A deliberately-seeded leak scenario (that's the leak-bait pack idea that
  was considered and rejected — see Decision.md D-001). A PASS verdict on a
  clean install is sufficient acceptance evidence; you do not need to prove
  HeapHammer catches a leak here, since that's HeapHammer's own test
  responsibility, already covered in its own repo (86 automated tests, per
  its published description).
- CurseForge/Modrinth publication (that's M2, separate milestone).

## M1 acceptance checklist

- [x] Step 1: all 5 requested mods resolved via packwiz, `index.toml`
      committed; Fabric API is pinned as the required platform dependency
- [x] Step 2: clean server boot on Fabric 1.21.1, no mod-loading errors
- [x] Step 3: soak-test workflow produces both a HeapHammer verdict and a
      Spark profile URL for the same run
- [x] Any slug corrections or install-method decisions made along the way
      are recorded in Decision.md or this file, not left implicit
- [x] README.md updated if any command in it needed correcting

## M3: Multi-version expansion — per-version mod matrix

Each pack lives in `packs/<version>/` with its own `pack.toml`,
`index.toml`, and `mods/`. All 6 packs have hash-consistency verification
(all mod hashes match index.toml, all index hashes match pack.toml).
All 6 packs have been server-boot verified under Java 21.

| MC Version | Fabric Loader | Fabric API | HeapHammer | Spark | Lithium | FerriteCore | Krypton |
|---|---|---|---|---|---|---|---|
| 1.16.5 | 0.19.5 | 0.42.0+1.16 | 1.0.0 | 1.6.0 | 0.6.6 | 2.1.1 | 0.1.2 |
| 1.18.2 | 0.19.5 | 0.77.0+1.18.2 | 1.0.0 | 1.10.39 | 0.10.3 | 4.2.1 | 0.1.9 |
| 1.19.2 | 0.19.5 | 0.77.0+1.19.2 | 1.0.0 | 1.10.37 | 0.11.1 | 5.0.3 | 0.2.1 |
| 1.20.1 | 0.19.5 | 0.92.12+1.20.1 | 1.0.0 | 1.10.53 | 0.11.4 | 6.0.1 | 0.2.3 |
| 1.21.1 | 0.19.5 | 0.116.17+1.21.1 | 1.0.0 | 1.10.109 | 0.15.4 | 7.0.3 | 0.2.8 |
| 1.21.4 | 0.19.5 | 0.119.4+1.21.4 | 1.0.0 | 1.10.121 | 0.15.3 | 7.1.3 | 0.2.8 |

Note: `pack.toml` pins `fabric = "0.15.11"` for 1.16.5/1.18.2/1.19.2/1.20.1
as a minimum loader floor. The Fabric installer was observed to install
Loader 0.19.5 (the latest at verification time) for all 6 versions, which
satisfies the minimum. The 1.21.1 and 1.21.4 packs pin `fabric = "0.19.5"`
explicitly.

### M3 per-version boot verification receipts

All boots used a disposable `.verify/<version>/` workspace, Fabric
installer `-downloadMinecraft`, packwiz-installer-bootstrap against a
local `packwiz serve` instance, `online-mode=false`, and a non-default
server port (25585) to avoid conflicts. Java 21 (Eclipse Temurin
21.0.12.101-hotspot) was used for every version.

#### 1.16.5 — PASS (with known HeapHammer jar caveat)

- Mods loaded (44 total): fabric 0.42.0+1.16, fabricloader 0.19.5,
  ferritecore 2.1.1, heaphammer 1.0.0, krypton 0.1.2, lithium 0.6.6,
  spark 1.6.0.
- `Done (13.791s)! For help, type "help"`
- Non-fatal warnings: SLF4J "No SLF4J providers were found" (defaults to
  NOP logger); offline mode; async-profiler not supported on
  windows11/amd64 (built-in Java engine used).
- **Known caveat (HeapHammer jar bug, not a pack bug):** the published
  HeapHammer 1.16.5 jar (`heaphammer-1.0.0-MC1.16.5-Fabric.jar`,
  CurseForge file-id 8840061) declares `org.slf4j:slf4j-api:2.0.13` as an
  `implementation` dependency in its Gradle build, which means slf4j-api
  is NOT bundled into the jar. Minecraft 1.16.5 does not ship slf4j on
  its classpath (unlike 1.17+), so the mod fails with
  `NoClassDefFoundError: org/slf4j/LoggerFactory` on a stock install.
  The verification boot was completed by adding `slf4j-api-2.0.13.jar`
  to the `fabric-server-launch.jar` manifest `Class-Path` as a
  verification-only workaround. The fix belongs in the HeapHammer repo
  (change `implementation` to `include` for slf4j-api on the 1.16.5
  branch) — per AGENTS.md, the pack repo does not modify HeapHammer.
  The pack metadata itself is correct; the 1.16.5 pack should not be
  published until HeapHammer 1.16.5 ships a jar that bundles slf4j-api.
  **Update 2026-12-20:** still true for HeapHammer 1.2.1
  (`heaphammer-1.16.5-fabric-1.2.1.jar`, file-id 9068046). The "Pack
  checks" CI boot job fails with `NoClassDefFoundError:
  org/slf4j/LoggerFactory` at `HeapHammer.<clinit>`.
  **Resolved 2026-12-21:** HeapHammer 1.2.2 bundles slf4j-api 1.7.36 and
  log4j-slf4j-impl 2.8.1 (heaphammer#169). The pack pins
  `heaphammer-1.16.5-fabric-1.2.2.jar` (file-id 10500052); the CI boot job
  is the receipt.

#### 1.18.2 — PASS

- Mods loaded (46 total): fabric-api 0.77.0+1.18.2, fabricloader 0.19.5,
  ferritecore 4.2.1, heaphammer 1.0.0, krypton 0.1.9, lithium 0.10.3,
  spark 1.10.39.
- `Done (20.093s)! For help, type "help"`
- Non-fatal warnings: offline mode; async-profiler fallback to built-in
  Java engine; lithium/krypton `@Redirect` conflict on
  `EntityTrackerMixin` (resolved by mixin priority, not a crash).

#### 1.19.2 — PASS

- Mods loaded (49 total): fabric-api 0.77.0+1.19.2, fabricloader 0.19.5,
  ferritecore 5.0.3, heaphammer 1.0.0, krypton 0.2.1, lithium 0.11.1,
  spark 1.10.37.
- `Done (39.029s)! For help, type "help"`
- Non-fatal warnings: offline mode; async-profiler fallback to built-in
  Java engine; ferritecore force-disables lithium's
  `alloc.blockstate.StateMixin`; krypton force-disables lithium's
  `world.player_chunk_tick.ThreadedAnvilChunkStorageMixin`.
- HeapHammer initialized and registered commands; Spark started
  background profiler; Krypton initialized.

#### 1.20.1 — PASS

- Mods loaded (52 total): fabric-api 0.92.12+1.20.1, fabricloader 0.19.5,
  ferritecore 6.0.1, heaphammer 1.0.0, krypton 0.2.3, lithium 0.11.4,
  spark 1.10.53.
- `Done (19.043s)! For help, type "help"`
- Non-fatal warnings: offline mode; async-profiler fallback.
- HeapHammer initialized and registered commands; Spark started
  background profiler; Krypton initialized.

#### 1.21.1 — PASS (M1, 2026-09-09)

- Verified during M1. See Step 2 and Step 3 receipts above. Soak test
  produced `Verdict: PASS`, slope `-2.29 MB/cycle`, `R² = 0.02`, and
  Spark profile [https://spark.lucko.me/1P5tmAZSNn](https://spark.lucko.me/1P5tmAZSNn).

#### 1.21.4 — PASS

- Mods loaded: fabric-api 0.119.4+1.21.4, fabricloader 0.19.5,
  ferritecore 7.1.3, heaphammer 1.0.0, krypton 0.2.8, lithium
  0.15.3+mc1.21.4, spark 1.10.121.
- `Done (7.054s)! For help, type "help"`
- Non-fatal warnings: offline mode; async-profiler fallback.
- HeapHammer initialized and registered commands; Spark started
  background profiler; Krypton initialized; world created and prepared.

### M3 verification checklist

- [x] All 6 packs have 6 mods (HeapHammer, Spark, Lithium, FerriteCore,
      Krypton, Fabric API)
- [x] All mod file hashes match index.toml entries for all 6 packs
- [x] All index.toml hashes match pack.toml `[index].hash` for all 6 packs
- [x] All pack.toml files carry `license = "LGPL-3.0-only"`
- [x] Server-boot verification for 1.16.5 (PASS with HeapHammer slf4j caveat)
- [x] Server-boot verification for 1.18.2 (PASS)
- [x] Server-boot verification for 1.19.2 (PASS)
- [x] Server-boot verification for 1.20.1 (PASS)
- [x] Server-boot verification for 1.21.1 (PASS, M1)
- [x] Server-boot verification for 1.21.4 (PASS)

## Pack 1.2.0: 26.1.2 and 26.3 receipts (2026-12-26)

Run on Linux with OpenJDK 25, Fabric Loader 0.19.5, a 2 GB heap and a flat world.
The mods were the exact CurseForge files the pins name, checked by sha1. The "Pack
checks" workflow repeats the install and the first two runs through
packwiz-installer.

| | 26.1.2 | 26.3 |
|---|---|---|
| HeapHammer | 1.3.1 | 1.3.1 |
| Spark | 1.10.199 (beta) | 1.10.199 (beta) |
| Lithium | 0.24.7 | 0.26.6 |
| FerriteCore | 9.0.0 | 9.0.0 |
| Krypton | 0.3.0 | 0.3.2 |
| Fabric API | 0.155.5 | 0.170.0 |
| Server start | `Done (1.353s)!` | `Done (1.526s)!` |
| `/hh doctor` | `Server status: READY` | `Server status: READY` |
| `/hh run chunks` | PASS, 0.02 MB/cycle | PASS, 0.02 MB/cycle |
| `/hh run entities` | PASS, 0.49 MB/cycle | PASS, 0.44 MB/cycle |
| `/hh run players`, one player online | PASS, 0.78 MB/cycle | PASS, 0.01 MB/cycle |
| Spark profile over the first two runs | saved to a file | saved to a file |
| Game client with this pack joins | yes | yes |
| Vanilla client without mods joins | yes | yes |

- Not tried: the import through the CurseForge app, and Spark's upload to
  `spark.lucko.me` (the test machine could not reach it, so `--save-to-file` was
  used).
- On 26.3 Spark once printed a `NullPointerException` from
  `MinecraftPlayerPingProvider` in the second before the server was ready (one of
  two starts). It is harmless: the server started and profiling worked.
