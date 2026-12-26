# HeapHammer Diagnostics Pack

A Fabric Minecraft modpack for server admins: a one-install soak-test
toolkit combining [HeapHammer](https://www.curseforge.com/minecraft/mc-mods/heaphammer)
(on-demand memory-leak detector) with a profiler and a small set of
tested-safe optimizers, so a SUSPICIOUS verdict comes with a flame graph
attached instead of just a string.

See [Business.md](Business.md) for the problem this solves and who it's for,
[Decision.md](Decision.md) for why this mod set and version target were
chosen, and [Milestones.md](Milestones.md) for what "done" looks like.

## Supported versions

| MC Version | Fabric Loader | Java | Pack directory |
|---|---|---|---|
| 1.16.5 | 0.15.11+ | 8+ | `packs/1.16.5/` |
| 1.18.2 | 0.15.11+ | 17+ | `packs/1.18.2/` |
| 1.20.1 | 0.16.10+ | 17+ | `packs/1.20.1/` |
| 1.21.1 | 0.19.5 | 21 | `packs/1.21.1/` |
| 26.1.2 | 0.19.5 | 25 | `packs/26.1.2/` |
| 26.3 | 0.19.5 | 25 | `packs/26.3/` |

CI boots every pack on the Java that Minecraft asks for, which is also the one
the CurseForge app uses: Java 8 for 1.16.5, 17 for 1.18.2 and 1.20.1, 21 for
1.21.1, and 25 for 26.1.2 and 26.3. The three oldest packs also boot on Java 21.
After the boot it runs `/hh run chunks` and `/hh run entities` and fails if
either gives no report. On CurseForge (project 1891840) the pack ships for all
six versions.

The packs for 26.1.2 and 26.3 are new in pack version 1.2.0. The four older
packs did not change and stay at 1.1.1.

Forge versions (1.7.10, 1.12.2) are not supported — the optimizer mods
(Lithium, Krypton, FerriteCore) are Fabric-only (see Decision.md D-003,
D-004 supersession).

## What's bundled

| Mod | Role |
|---|---|
| [HeapHammer](https://www.curseforge.com/minecraft/mc-mods/heaphammer) | leak/regression detector — the reason this pack exists |
| [Spark](https://www.curseforge.com/minecraft/mc-mods/spark) | profiler — CPU/tick/heap visibility during a HeapHammer run |
| [Lithium](https://www.curseforge.com/minecraft/mc-mods/lithium) | optimizer — vanilla logic rewrite, no behavior change |
| [FerriteCore](https://www.curseforge.com/minecraft/mc-mods/ferrite-core) | optimizer — memory dedup |
| [Krypton](https://www.curseforge.com/minecraft/mc-mods/krypton) | optimizer — network stack |

All five mods plus Fabric API are present in every version's pack. Fabric
API is a required platform dependency, not an additional user-facing
feature mod. No mod had to be left out for 26.1.2 or 26.3. Spark is a beta file
there, because its author has published only betas for those versions. Per-version mod versions are recorded in each
`packs/<version>/mods/*.pw.toml`.

## Soak-test workflow

```
/hh doctor
/spark profiler start
/hh run chunks
/spark profiler stop
```

The verdict appears in the console and in the chat of everyone who may use
`/hh` after a minute or two; `/hh report show last` prints it again. Right after a server start, run
the test twice: Minecraft still fills its caches during the first run.

Read the HeapHammer verdict (PASS / PASS (plateau) / SUSPICIOUS) alongside
the Spark flame graph/heap summary for the same window. If you're chasing a
leak after adding a new mod, run the cycle before and after and diff with
`/hh report diff <runA> <runB>`.

## Building the pack

This project uses [packwiz](https://packwiz.infra.link/) (`pack.toml` +
`index.toml`, git-friendly TOML) as the single source that exports to both
CurseForge and Modrinth formats.

Each version's pack lives in `packs/<version>/` with its own `pack.toml`,
`index.toml`, and `mods/` directory. To recreate or update a specific
version's mod pins, from the repo root:

```bash
# install packwiz, then for each version (e.g. 1.20.1):
cd packs/1.20.1
packwiz curseforge add heaphammer
packwiz curseforge add spark
packwiz curseforge add lithium
packwiz curseforge add ferritecore
packwiz curseforge add krypton
packwiz curseforge add fabric-api
```

All six pins are CurseForge-sourced so the CurseForge export references
every mod by project/file ID (CurseForge moderation rejects packs that
bundle CurseForge-available mods as overrides). The resolved CurseForge
project/file IDs are recorded in each `mods/*.pw.toml`. HeapHammer is not
yet approved on Modrinth (see Decision.md's open follow-up); the CurseForge
pin is the single source for both exports until that lands.

## Status

M1 complete (1.21.1 verified): the five requested mods are pinned, the
pack boots on a real Fabric 1.21.1 server, and the documented soak-test
workflow produced both a HeapHammer verdict and a Spark profile. M3
multi-version expansion complete (6 versions boot-verified under Java 21 on
HeapHammer 1.0.0). Since 2026-12-20 the pack ships 4 versions (1.16.5,
1.18.2, 1.20.1, 1.21.1), the Fabric lines HeapHammer still releases; 1.19.2
and 1.21.4 were dropped (Decision.md). On 2026-12-26 packs for 26.1.2 and 26.3
were added, so there are 6 again. See
[Milestones.md](Milestones.md) and [Testing.md](Testing.md) for per-version
verification receipts.
