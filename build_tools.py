"""Local C# compilation against the installed game's .NET 6 / interop APIs."""
from pathlib import Path
import json
import subprocess


def compile_cs(source, output, game, sdk, *, library=False, extra_refs=()):
    source, output, game, sdk = map(Path, (source, output, game, sdk))
    compilers = sorted((sdk / "sdk").glob("*/Roslyn/bincore/csc.dll"))
    if not compilers:
        raise RuntimeError("--sdk must point to a full .NET SDK directory containing dotnet and sdk/")
    runtime = game / "dotnet/shared/Microsoft.NETCore.App/6.0.36"
    if not runtime.is_dir():
        raise RuntimeError("Install the ARM64 .NET 6.0.36 runtime into GAME/dotnet first.")
    output.parent.mkdir(parents=True, exist_ok=True)
    references = list(runtime.glob("*.dll")) + [game / "MelonLoader/net6/Mono.Cecil.dll"]
    references += list(map(Path, extra_refs))
    command = [str(sdk / "dotnet"), str(compilers[-1]), "-nologo", "-deterministic",
               "-target:" + ("library" if library else "exe"), "-out:" + str(output)]
    subprocess.run(command + ["-r:" + str(p) for p in references] + [str(source)], check=True)
    if not library:
        output.with_suffix(".runtimeconfig.json").write_text(json.dumps({
            "runtimeOptions": {"tfm": "net6.0", "framework": {
                "name": "Microsoft.NETCore.App", "version": "6.0.36"}}}))
        import shutil
        shutil.copy2(game / "MelonLoader/net6/Mono.Cecil.dll", output.parent / "Mono.Cecil.dll")


def execute_tool(output, game, *arguments):
    subprocess.run([str(Path(game) / "dotnet/dotnet"), str(output), *map(str, arguments)], check=True)
