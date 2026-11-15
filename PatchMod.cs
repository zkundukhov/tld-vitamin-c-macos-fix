using System;
using System.IO;
using System.Linq;
using Mono.Cecil;
using Mono.Cecil.Cil;

// Rewrites a locally supplied, hash-checked pure-IL mod. No upstream DLLs are bundled.
class PatchMod
{
    static void Main(string[] args)
    {
        using var module = ModuleDefinition.ReadModule(args[0]);
        if ((module.Attributes & ModuleAttributes.ILOnly) == 0 ||
            module.GetTypes().SelectMany(t => t.Methods).Any(m => m.IsPInvokeImpl))
            throw new InvalidOperationException("Native/mixed-mode assemblies need separate review.");
        int games = 0;
        foreach (var attribute in module.Assembly.CustomAttributes.Where(a => a.AttributeType.Name == "MelonGameAttribute"))
        {
            if ((string)attribute.ConstructorArguments[0].Value != "Hinterland" ||
                (string)attribute.ConstructorArguments[1].Value != "TheLongDark")
                throw new InvalidOperationException("Unexpected game restriction.");
            attribute.ConstructorArguments[1] = new CustomAttributeArgument(module.TypeSystem.String, "tld");
            games++;
        }
        if (games != 1) throw new InvalidOperationException("Expected exactly one game restriction.");
        module.Architecture = TargetArchitecture.I386;
        module.Attributes &= ~(ModuleAttributes.Required32Bit | ModuleAttributes.Preferred32Bit);
        if (module.GetType("GearInfo.Main") != null)
        {
            if (args.Length != 3) throw new InvalidOperationException("GearInfo requires its compatibility helper.");
            using var helper = ModuleDefinition.ReadModule(args[2]);
            var bridge = module.ImportReference(helper.GetType("GearInfoMacCompat").Methods.Single(m => m.Name == "LoadGearItemPrefab"));
            int calls = 0;
            foreach (var method in module.GetTypes().SelectMany(t => t.Methods).Where(m => m.HasBody))
            foreach (var i in method.Body.Instructions)
            {
                if (i.Operand is MethodReference call && call.DeclaringType.FullName == "Il2Cpp.GearItem" && call.Name == "LoadGearItemPrefab")
                {
                    i.Operand = bridge;
                    calls++;
                }
                if (method.DeclaringType.Name == "InfoHarvester" && i.OpCode == OpCodes.Ldstr && (string)i.Operand == "\\")
                    i.Operand = "/";
            }
            if (calls != 1) throw new InvalidOperationException("Unexpected GearInfo API call count.");
        }
        if (File.Exists(args[1])) throw new IOException("Output already exists.");
        module.Write(args[1]);
        Console.WriteLine("Patched pure IL for macOS game name tld: " + Path.GetFileName(args[1]));
    }
}
