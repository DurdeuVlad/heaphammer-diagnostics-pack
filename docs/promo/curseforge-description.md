![HeapHammer Diagnostics Pack](https://media.forgecdn.net/attachments/2505/40/diagnostics-pack-banner-26-3-jpg.jpg)

# Find which mod leaks memory or lags your server

Your server ran fine for a week, then started eating RAM and stuttering. Which of your 200 mods did it? **HeapHammer Diagnostics Pack** gives you the tools to find out in minutes instead of waiting days for it to happen again: a leak detector, a profiler and a small set of safe optimizers, tested together on every supported version.

## How to find the leaking mod

1. **Baseline.** Start the pack as it ships, open a world (or a dedicated server), and run a soak test: `/hh run chunks`. Expect **PASS**. If the game has just started, run it twice: the first run still fills Minecraft's caches.
2. **Add one suspect.** Copy one mod from your server into the pack's `mods` folder, restart, and replay the exact same run with `/hh rerun <run id>`.
3. **Compare.** `/hh report diff <run A> <run B>` shows the change. A leaking mod flips the verdict to **SUSPICIOUS** and the retained-memory slope jumps. Spark's flame graph shows where the tick time went.

Repeat with the next suspect, or add your mods in halves to narrow down a big pack fast.

## What's inside

| Mod | What it does here |
| --- | --- |
| [HeapHammer](https://www.curseforge.com/minecraft/mc-mods/heaphammer) | Replays hours of chunk loading, mob farms, machines and player joins in minutes, then gives one verdict: PASS, PASS (plateau), SUSPICIOUS or FAIL, with the slope, R² and a replay line. |
| [Spark](https://www.curseforge.com/minecraft/mc-mods/spark) | CPU, tick and heap profiler for the same window, so a bad verdict comes with a flame graph. |
| [Lithium](https://www.curseforge.com/minecraft/mc-mods/lithium) | Faster vanilla game logic, no gameplay changes. |
| [FerriteCore](https://www.curseforge.com/minecraft/mc-mods/ferritecore) | Lower memory use by deduplicating block states and models. |
| [Krypton](https://www.curseforge.com/minecraft/mc-mods/krypton) | Leaner network stack. |
| [Fabric API](https://www.curseforge.com/minecraft/mc-mods/fabric-api) | The library the mods above run on. |

The optimizers were picked because they change performance, not behavior, so they do not hide or cause the leaks you are hunting.

## A soak test in five commands

```
/hh doctor
/spark profiler start
/hh run chunks
/spark profiler stop
/hh report show last
```

Other workloads: `/hh run entities` (mob farm swarms), `/hh run blockentities` (machines placed and broken), `/hh run players` (players joining and leaving). `/hh diagnostics histogram` lists the classes using the most memory. `/hh stop` and `/hh cleanup` end a run at any time.

## Supported versions

| Minecraft | Loader | Java |
| --- | --- | --- |
| 26.3 | Fabric 0.19.5 | 25 |
| 26.1.2 | Fabric 0.19.5 | 25 |
| 1.21.1 | Fabric 0.19.5 | 21 |
| 1.20.1 | Fabric 0.16.10 | 17 or newer |
| 1.18.2 | Fabric 0.15.11 | 17 or newer |
| 1.16.5 | Fabric 0.15.11 | 8 or newer |

Every version boots a real dedicated server and runs a HeapHammer leak test in automated checks on each change and every week. HeapHammer is updated in the pack as soon as a new release is out.

## Good to know

- Run soak tests on a copy of your world or a test world, not your live server. HeapHammer has safety limits and a memory circuit breaker, but a leak test is still a stress test.
- In single player, enable cheats (or open to LAN with cheats) to use the commands.
- Players joining a server running this pack do not need to install anything for HeapHammer.

Source and issues: [GitHub](https://github.com/DurdeuVlad/heaphammer-diagnostics-pack) · License: LGPL-3.0. Each bundled mod keeps its own license.

***

Found a bug, or have an idea for this pack? Tell us in the [Dwurdy Workshop Discord](https://discord.gg/JEEffxDDMW), where we maintain it. Developers, testers, 3D modellers and 2D artists are welcome, and any help is appreciated.

We also maintain: [HeapHammer](https://www.curseforge.com/minecraft/mc-mods/heaphammer), [Create: Contour](https://www.curseforge.com/minecraft/mc-mods/create-contour), [Dawnmine](https://www.curseforge.com/minecraft/mc-mods/dawnmine), [Dungeon World](https://www.curseforge.com/minecraft/mc-mods/dungeon-world), [Dwurdy Sharks](https://www.curseforge.com/minecraft/mc-mods/dwurdy-sharks), [Gatehouse](https://www.curseforge.com/minecraft/mc-mods/gatehouse), [ItemGraph](https://www.curseforge.com/minecraft/mc-mods/itemgraph), [Lifepath](https://www.curseforge.com/minecraft/mc-mods/lifepath), [Straja](https://www.curseforge.com/minecraft/mc-mods/straja), [StoryNPCs](https://www.curseforge.com/minecraft/mc-mods/storynpcs).
