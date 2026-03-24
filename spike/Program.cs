using System.Collections.Generic;
using System;
using System.IO;
using UAssetAPI;
using UAssetAPI.ExportTypes;
using UAssetAPI.PropertyTypes.Objects;
using UAssetAPI.UnrealTypes;

// Load EN and KO versions
var enPath = @"C:\Users\noel\Documents\GitHub\tales-of-arise-dualsub\samples\Arise\Content\Localize\Text\en-US\Release\Arise\String\Battle\STR_BATTLE.uasset";
var koPath = @"C:\Users\noel\Documents\GitHub\tales-of-arise-dualsub\samples\Arise\Content\Localize\Text\ko-KR\Release\Arise\String\Battle\STR_BATTLE.uasset";

var enAsset = new UAsset(enPath, EngineVersion.VER_UE4_20);
var koAsset = new UAsset(koPath, EngineVersion.VER_UE4_20);

// Build KO lookup: Id -> CultureInvariantString
var koTexts = new Dictionary<string, string>();
foreach (var export in koAsset.Exports)
{
    if (export is not NormalExport ne || ne.Data.Count < 2) continue;
    if (ne.Data[0] is StrPropertyData idProp && ne.Data[1] is TextPropertyData textProp)
    {
        var cis = textProp.CultureInvariantString?.ToString() ?? "";
        koTexts[idProp.Value.Value] = cis;
    }
}
Console.WriteLine($"KO entries loaded: {koTexts.Count}");

// Merge into EN asset
int merged = 0;
foreach (var export in enAsset.Exports)
{
    if (export is not NormalExport ne || ne.Data.Count < 2) continue;
    if (ne.Data[0] is StrPropertyData idProp && ne.Data[1] is TextPropertyData textProp)
    {
        string enText = textProp.CultureInvariantString?.ToString() ?? "";
        string id = idProp.Value.Value;

        if (koTexts.TryGetValue(id, out var koText) && !string.IsNullOrEmpty(koText) && koText != enText)
        {
            string mergedText = $"{enText}\n{koText}";
            textProp.CultureInvariantString = FString.FromString(mergedText);
            merged++;
            if (merged <= 5)
                Console.WriteLine($"  Merged [{id}]: \"{enText}\" + \"{koText}\"");
        }
    }
}
Console.WriteLine($"\nTotal merged: {merged}");

// Save merged file
var outDir = @"C:\Users\noel\Documents\GitHub\tales-of-arise-dualsub\spike\output";
Directory.CreateDirectory(outDir);
var outPath = Path.Combine(outDir, "STR_BATTLE.uasset");
enAsset.Write(outPath);
Console.WriteLine($"Saved to: {outPath}");

// Verify the saved file can be re-read
var verifyAsset = new UAsset(outPath, EngineVersion.VER_UE4_20);
int count = 0;
foreach (var export in verifyAsset.Exports)
{
    if (export is NormalExport ne && ne.Data.Count >= 2)
    {
        if (ne.Data[1] is TextPropertyData tp)
        {
            var text = tp.CultureInvariantString?.ToString() ?? "";
            if (text.Contains("\n"))
            {
                count++;
                if (count <= 3)
                    Console.WriteLine($"  Verified [{ne.Data[0].RawValue}]: {text}");
            }
        }
    }
}
Console.WriteLine($"Verified {count} merged entries in saved file");

// Check file sizes
var enSize = new FileInfo(enPath.Replace(".uasset", ".uexp")).Length;
var outExpSize = new FileInfo(outPath.Replace(".uasset", ".uexp")).Length;
Console.WriteLine($"EN .uexp: {enSize} bytes -> Merged .uexp: {outExpSize} bytes");
