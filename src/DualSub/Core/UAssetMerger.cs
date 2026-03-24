using UAssetAPI;
using UAssetAPI.ExportTypes;
using UAssetAPI.PropertyTypes.Objects;
using UAssetAPI.UnrealTypes;

namespace DualSub.Core;

public record MergeResult(string FilePath, int TotalEntries, int MergedCount, int SkippedCount);

public class UAssetMerger
{
    private readonly MergeRule _rule;
    private readonly string _sep;
    private readonly string _multiSep;
    private readonly string _itemSep;

    public UAssetMerger(MergeRule rule, string sep, string multiSep, string itemSep)
    {
        _rule = rule; _sep = sep; _multiSep = multiSep; _itemSep = itemSep;
    }

    public MergeResult MergeFile(string enAssetPath, string koAssetPath, string outputDir)
    {
        var enAsset = new UAsset(enAssetPath, EngineVersion.VER_UE4_20);
        var koAsset = new UAsset(koAssetPath, EngineVersion.VER_UE4_20);

        // Build KO lookup by finding Id+Text properties by NAME (not position)
        // This handles both StringDictionary (Id at [0], Text at [1])
        // and MessageData formats (Id at [3], Text at [4])
        var koTexts = new Dictionary<string, string>();
        foreach (var export in koAsset.Exports)
        {
            if (export is not NormalExport ne) continue;
            var idProp = ne.Data.OfType<StrPropertyData>().FirstOrDefault(p => p.Name.ToString() == "Id");
            var textProp = ne.Data.OfType<TextPropertyData>().FirstOrDefault(p => p.Name.ToString() == "Text");
            if (idProp != null && textProp != null)
                koTexts[idProp.Value.Value] = textProp.CultureInvariantString?.ToString() ?? "";
        }

        int total = 0, merged = 0, skipped = 0;
        foreach (var export in enAsset.Exports)
        {
            if (export is not NormalExport ne) continue;
            var enId = ne.Data.OfType<StrPropertyData>().FirstOrDefault(p => p.Name.ToString() == "Id");
            var enText = ne.Data.OfType<TextPropertyData>().FirstOrDefault(p => p.Name.ToString() == "Text");
            if (enId == null || enText == null) continue;

            total++;
            string enStr = enText.CultureInvariantString?.ToString() ?? "";
            string id = enId.Value.Value;

            if (koTexts.TryGetValue(id, out var koStr))
            {
                string result = TextMerger.Merge(enStr, koStr, _rule, _sep, _multiSep, _itemSep);
                if (result != enStr)
                {
                    enText.CultureInvariantString = FString.FromString(result);
                    merged++;
                }
                else skipped++;
            }
            else skipped++;
        }

        Directory.CreateDirectory(outputDir);
        var outPath = Path.Combine(outputDir, Path.GetFileName(enAssetPath));
        enAsset.Write(outPath);

        return new MergeResult(outPath, total, merged, skipped);
    }
}
