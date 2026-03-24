using System;
using UAssetAPI;
using UAssetAPI.ExportTypes;
using UAssetAPI.PropertyTypes.Objects;
using UAssetAPI.UnrealTypes;

var path = @"C:\Users\noel\AppData\Local\Temp\dualsub_work\extracted\Arise\Content\Localize\Text\en-US\Release\Arise\String\MessageData\MEP\010\MSG_MEP_010_00100.uasset";
var asset = new UAsset(path, EngineVersion.VER_UE4_20);

Console.WriteLine($"Exports: {asset.Exports.Count}");
foreach (var export in asset.Exports)
{
    Console.WriteLine($"\n  {export.GetType().Name}: {export.ObjectName}");
    if (export is NormalExport ne)
    {
        Console.WriteLine($"    Properties: {ne.Data.Count}");
        foreach (var prop in ne.Data)
        {
            var val = prop.RawValue?.ToString() ?? "null";
            if (val.Length > 100) val = val[..100] + "...";
            Console.WriteLine($"    {prop.GetType().Name}: {prop.Name} = {val}");
        }
    }
}
