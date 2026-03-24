using System;
using UAssetAPI;
using UAssetAPI.ExportTypes;
using UAssetAPI.PropertyTypes.Objects;
using UAssetAPI.PropertyTypes.Structs;
using UAssetAPI.UnrealTypes;

void DumpProp(PropertyData p, string indent, int depth = 0)
{
    if (depth > 6) return;
    var val = p.RawValue?.ToString() ?? "null";
    if (val.Length > 80) val = val[..80] + "...";
    Console.WriteLine($"{indent}{p.GetType().Name}: {p.Name} = {val}");
    if (p is TextPropertyData tp)
        Console.WriteLine($"{indent}  CIS: {tp.CultureInvariantString}");
    if (p is StrPropertyData sp2)
        Console.WriteLine($"{indent}  Val: {sp2.Value}");
    if (p is StructPropertyData spd)
        foreach (var f in spd.Value) DumpProp(f, indent + "  ", depth + 1);
    if (p is MapPropertyData map)
    {
        int i = 0;
        foreach (var kv in map.Value)
        {
            if (i >= 3) { Console.WriteLine($"{indent}  ... {map.Value.Count - i} more entries"); break; }
            DumpProp(kv.Key, indent + "  K:", depth + 1);
            DumpProp(kv.Value, indent + "  V:", depth + 1);
            i++;
        }
    }
    if (p is ArrayPropertyData arr)
    {
        for (int i = 0; i < Math.Min(3, arr.Value.Length); i++)
            DumpProp(arr.Value[i], indent + "  ", depth + 1);
        if (arr.Value.Length > 3) Console.WriteLine($"{indent}  ... {arr.Value.Length - 3} more");
    }
}

// Use a file with actual content
var path = @"C:\Users\noel\AppData\Local\Temp\dualsub_work\extracted\Arise\Content\Localize\Text\en-US\Release\Arise\String\MessageData\MEP\010\MSG_MEP_010_00210.uasset";
var asset = new UAsset(path, EngineVersion.VER_UE4_20);

foreach (var export in asset.Exports)
{
    if (export is not NormalExport ne) continue;
    Console.WriteLine($"Export: {ne.ObjectName} ({ne.Data.Count} props)");
    foreach (var prop in ne.Data)
        DumpProp(prop, "  ");
}
