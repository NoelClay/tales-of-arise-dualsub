using Xunit;
using DualSub.Core;

namespace DualSub.Tests;

public class UAssetMergerTests
{
    private static readonly string SamplesRoot = Path.GetFullPath(
        Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "..", "..",
            "samples", "Arise", "Content", "Localize", "Text"));

    [Fact]
    public void MergeFile_ProducesDualText()
    {
        var enPath = Path.Combine(SamplesRoot, "en-US", "Release", "Arise", "String", "Battle", "STR_BATTLE.uasset");
        var koPath = Path.Combine(SamplesRoot, "ko-KR", "Release", "Arise", "String", "Battle", "STR_BATTLE.uasset");

        if (!File.Exists(enPath)) { Assert.Fail($"Sample not found: {enPath}"); return; }

        var outDir = Path.Combine(Path.GetTempPath(), "dualsub_test_" + Guid.NewGuid().ToString("N")[..8]);
        Directory.CreateDirectory(outDir);

        try
        {
            var merger = new UAssetMerger(MergeRule.DualLine, "\n", "\n━━━\n", " / ");
            var result = merger.MergeFile(enPath, koPath, outDir);

            Assert.True(result.MergedCount > 0, $"Expected merges but got {result.MergedCount}");
            Assert.True(File.Exists(Path.Combine(outDir, "STR_BATTLE.uasset")));
            Assert.True(File.Exists(Path.Combine(outDir, "STR_BATTLE.uexp")));

            // Verify merged content
            var verify = new UAssetAPI.UAsset(
                Path.Combine(outDir, "STR_BATTLE.uasset"),
                UAssetAPI.UnrealTypes.EngineVersion.VER_UE4_20);

            bool foundDual = false;
            foreach (var export in verify.Exports)
            {
                if (export is UAssetAPI.ExportTypes.NormalExport ne)
                {
                    foreach (var prop in ne.Data)
                    {
                        if (prop is UAssetAPI.PropertyTypes.Objects.TextPropertyData tp)
                        {
                            var text = tp.CultureInvariantString?.ToString() ?? "";
                            if (text.Contains("\n")) foundDual = true;
                        }
                    }
                }
            }
            Assert.True(foundDual, "Should find at least one dual-language entry");
        }
        finally { Directory.Delete(outDir, true); }
    }
}
