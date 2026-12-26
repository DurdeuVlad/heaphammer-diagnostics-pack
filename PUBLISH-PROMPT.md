# Publishing the HeapHammer Diagnostics Pack

This file used to hold a one-off browser publication prompt for pack 0.1.0
(six versions, CurseForge and Modrinth, HeapHammer 1.0.0). It is superseded:

- CurseForge is the only platform. Modrinth is not used.
- The pack ships six versions (1.16.5, 1.18.2, 1.20.1, 1.21.1, 26.1.2, 26.3) on
  HeapHammer 1.3.1. 1.19.2 and 1.21.4 were dropped (Decision.md).
- The 1.16.5 slf4j crash is fixed in HeapHammer 1.2.2.

Current sources of truth:

- Release steps: CONTRIBUTING.md, "Releasing on CurseForge".
- Upload files: `scripts/export-curseforge.sh` locally, or the
  `curseforge-modpack-zips` artifact of the "Pack checks" workflow.
- Listing text: `docs/promo/curseforge-description.md`.
- Listing images: `docs/promo/out/` (rendered by `docs/promo/src/build.py`).
