#!/usr/bin/env python3
"""Patch a user-downloaded upstream mod; preserve its original file."""
from pathlib import Path
import argparse
import hashlib
import json
import tempfile
from build_tools import compile_cs, execute_tool


def main():
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path, required=True, help="Directory containing tld.app and MelonLoader/")
    parser.add_argument("--sdk", type=Path, required=True, help="Full ARM64 .NET SDK 9 directory")
    parser.add_argument("--input", type=Path, required=True, help="Original upstream DLL")
    parser.add_argument("--output", type=Path, default=here / "patched", help="New output directory")
    args = parser.parse_args()
    game, sdk = args.game.resolve(), args.sdk.resolve()
    entries = json.loads((here / "mods.json").read_text())
    digest = hashlib.sha256(args.input.read_bytes()).hexdigest()
    entry = next((item for item in entries if item["sha256"] == digest), None)
    if entry is None:
        raise SystemExit("Unrecognized input SHA-256; use the exact release linked in mods.json.")
    destination = args.output.resolve()
    output = destination / entry["name"]
    if output.exists():
        raise SystemExit("Output already exists; choose a fresh --output directory.")
    helper = destination / "GearInfoMacCompat.dll"
    if entry.get("helper") and helper.exists():
        raise SystemExit("Helper already exists; choose a fresh --output directory.")
    destination.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="tld-mod-patch-") as temporary:
        tool = Path(temporary) / "PatchMod.dll"
        compile_cs(here / "PatchMod.cs", tool, game, sdk)
        arguments = [args.input.resolve(), output]
        if entry.get("helper"):
            interop = game / "MelonLoader/Il2CppAssemblies"
            refs = [game / "MelonLoader/net6/Il2CppInterop.Runtime.dll"] + [
                interop / name for name in ("Assembly-CSharp.dll", "Il2Cppmscorlib.dll",
                                           "UnityEngine.CoreModule.dll", "Unity.Addressables.dll",
                                           "Unity.ResourceManager.dll")]
            compile_cs(here / "GearInfoMacCompat.cs", helper, game, sdk, library=True, extra_refs=refs)
            arguments.append(helper)
        execute_tool(tool, game, *arguments)
    print("Original SHA-256:", digest)
    print("Patched SHA-256:", hashlib.sha256(output.read_bytes()).hexdigest())
    print("Output:", output)


if __name__ == "__main__":
    main()
