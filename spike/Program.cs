using System;
using System.Collections.Generic;
using System.IO;
using UAssetAPI;
using UAssetAPI.ExportTypes;
using UAssetAPI.PropertyTypes.Structs;
using UAssetAPI.PropertyTypes.Objects;
using UAssetAPI.UnrealTypes;

var samplePath = @"C:\Users\noel\Documents\GitHub\tales-of-arise-dualsub\samples\Arise\Content\Localize\Text\en-US\Release\Arise\String\Battle\STR_BATTLE.uasset";

EngineVersion[] versions = {
    EngineVersion.VER_UE4_20, EngineVersion.VER_UE4_21,
    EngineVersion.VER_UE4_22, EngineVersion.VER_UE4_23,
    EngineVersion.VER_UE4_24, EngineVersion.VER_UE4_25,
    EngineVersion.VER_UE4_26, EngineVersion.VER_UE4_27
};

foreach (var ver in versions)
{
    try
    {
        var asset = new UAsset(samplePath, ver);
        bool eq = asset.VerifyBinaryEquality();
        Console.WriteLine($"{ver}: loaded, binary equality = {eq}");

        if (eq)
        {
            foreach (var export in asset.Exports)
            {
                Console.WriteLine($"  Export: {export.GetType().Name} - {export.ObjectName}");
                if (export is DataTableExport dt)
                {
                    Console.WriteLine($"  DataTable rows: {dt.Table.Data.Count}");
                    for (int i = 0; i < Math.Min(5, dt.Table.Data.Count); i++)
                    {
                        var row = dt.Table.Data[i];
                        Console.WriteLine($"    Row[{i}] Key={row.Name} Fields={row.Value.Count}");
                        foreach (var prop in row.Value)
                        {
                            var val = prop.RawValue?.ToString() ?? "null";
                            if (val.Length > 80) val = val.Substring(0, 80) + "...";
                            Console.WriteLine($"      {prop.GetType().Name}: {prop.Name} = {val}");
                        }
                    }
                }
            }
            break;
        }
    }
    catch (Exception ex)
    {
        var msg = ex.Message;
        if (msg.Length > 80) msg = msg.Substring(0, 80);
        Console.WriteLine($"{ver}: FAILED - {msg}");
    }
}
