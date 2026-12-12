# Vitamin C on TLD macOS ARM64 — InterloperHUDPro adapter

Local metadata adapter for **InterloperHUDPro 1.4.3** on **The Long Dark Survival 2.60**, Unity **6000.0.60f1**, native Apple Silicon.

**TLD 2.61 compatibility update (2026-12-12):** the same adapted DLL initializes without errors with the [updated 2.61 ARM64 loader](https://github.com/zkundukhov/tld-melonloader-arm64-fix) and **ModSettings 2.2.6**. The player confirmed successful Steam launch, loading a save and working gameplay with this mod enabled. The vitamin C widget's values were not separately re-audited on 2.61. No new changes to this mod's metadata patch are needed.

**Result:** the player confirmed that the vitamin C indicator appeared in the First Aid panel during manual gameplay. Initialization was also checked from logs. Tested on one Apple M4 Mac; long-session stability is not established.

This uses [EtherSystem's InterloperHUDPro](https://github.com/EtherSystem/InterloperHUDPro), not the older VitaminCTracker mod.

## What changes

- Match the game's macOS identity: `Hinterland/TheLongDark` → `Hinterland/tld`.
- Convert the upstream DLL's x64-only **pure-IL metadata** to AnyCPU, allowing the ARM64 CLR to JIT it.

The vitamin C calculations and UI are entirely the upstream mod's implementation. The patch does not enable scurvy, change nutrient values or alter difficulty rules.

## Install

1. Prepare [the pinned ARM64 loader](https://github.com/zkundukhov/tld-melonloader-arm64-fix) with the profile for your exact game build and its adapted ModSettings dependency (**2.2.6 for TLD 2.61**).
2. Download the exact original **InterloperHudPro.dll 1.4.3** from the URL in [`mods.json`](mods.json).
3. Close the game and patch the local download:

```sh
python3 patch_mod.py --game "/full/path/to/TheLongDark" \
  --sdk "/full/path/to/dotnet-sdk-9" \
  --input "/downloads/InterloperHudPro.dll"
```

The game directory must contain the installed ARM64 loader and .NET 6.0.36 runtime; `--sdk` points to a full ARM64 .NET SDK 9. The script requires the known upstream SHA-256 and rejects native/PInvoke assemblies. It preserves the original download and creates `patched/InterloperHudPro.dll`.

Copy that output to `GAME/Mods`, launch through the ARM64 wrapper, then open Mod Settings → **Interloper HUD PRO**. Enable **Show Vitamin C in First Aid**. To keep only that indicator, disable the other displayed information and set **Wind HUD display mode** to **Nothing**.

Inspect the indicator inside a survival world, where the game's nutrition system is initialized. A startup-screen test cannot verify it. The indicator and the presence of scurvy as a gameplay mechanic are different things.

## Undo and rights

With the game closed, remove the adapted DLL, or restore your original download.

No explicit license was listed for the upstream InterloperHUDPro repository when checked on 2026-11-16. Accordingly, this repository contains only independently written patch-tool code and instructions for modifying a user-supplied file. It does not redistribute the upstream source or DLL, and grants no rights to them.

Patch tooling is Apache-2.0 (`LICENSE`, `NOTICE`). This is an unofficial compatibility adapter, not an original vitamin C mod or an endorsed upstream release.
