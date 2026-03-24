using System.CommandLine;
using DualSub.Core;
using DualSub.Infrastructure;

namespace DualSub.Commands;

public static class AllCommand
{
    public static Command Create()
    {
        var gameDirOpt = new Option<string>("--game-dir", "Game installation directory") { IsRequired = true };
        var configOpt = new Option<string?>("--config", "YAML config path");
        var aesKeyOpt = new Option<string?>("--aes-key", "AES key override");
        var verboseOpt = new Option<bool>("--verbose", "Verbose output");

        var cmd = new Command("all", "Extract, merge, pack, and install dual subtitles")
        { gameDirOpt, configOpt, aesKeyOpt, verboseOpt };

        cmd.SetHandler((string gameDir, string? configPath, string? aesKey, bool verbose) =>
        {
            var config = AppConfig.Load(configPath);
            if (!string.IsNullOrEmpty(aesKey)) config.AesKey = aesKey;

            var paksDir = GamePaths.PaksDir(gameDir);
            if (!Directory.Exists(paksDir))
            {
                Console.Error.WriteLine($"Game paks not found: {paksDir}");
                return;
            }

            var workDir = Path.Combine(Path.GetTempPath(), "dualsub_work");
            var extractDir = Path.Combine(workDir, "extracted");
            var mergedDir = Path.Combine(workDir, "merged");
            if (Directory.Exists(workDir)) Directory.Delete(workDir, true);
            Directory.CreateDirectory(workDir);

            var repak = new RepakRunner(config.RepakPath, config.AesKey);

            // 1. Extract
            Console.WriteLine("=== Extracting text files ===");
            foreach (var chunk in GamePaths.PakChunks)
            {
                var pakPath = Path.Combine(paksDir, chunk);
                if (!File.Exists(pakPath)) continue;
                Console.WriteLine($"  {chunk}...");
                try
                {
                    repak.Extract(pakPath, extractDir, GamePaths.LocalizeTextPath(config.PrimaryLanguage));
                    repak.Extract(pakPath, extractDir, GamePaths.LocalizeTextPath(config.SecondaryLanguage));
                }
                catch (Exception ex) { if (verbose) Console.WriteLine($"    Warning: {ex.Message}"); }
            }

            // 2. Merge
            Console.WriteLine("=== Merging text files ===");
            var classifier = new Classifier(config.GetClassifierRules(), config.GetDefaultMergeRule());
            var enRoot = Path.Combine(extractDir, GamePaths.LocalizeTextPath(config.PrimaryLanguage).Replace('/', Path.DirectorySeparatorChar));
            var koRoot = Path.Combine(extractDir, GamePaths.LocalizeTextPath(config.SecondaryLanguage).Replace('/', Path.DirectorySeparatorChar));

            if (!Directory.Exists(enRoot))
            {
                Console.Error.WriteLine($"No extracted EN files at {enRoot}");
                return;
            }

            var enFiles = Directory.GetFiles(enRoot, "*.uasset", SearchOption.AllDirectories);
            int totalMerged = 0, totalFiles = 0;

            foreach (var enFile in enFiles)
            {
                var relative = Path.GetRelativePath(enRoot, enFile);
                var koFile = Path.Combine(koRoot, relative);
                if (!File.Exists(koFile)) continue;

                var rule = classifier.Classify(relative);
                var merger = new UAssetMerger(rule, config.Separator, config.MultilineSeparator, config.ItemSeparator);

                var outSubDir = Path.Combine(mergedDir,
                    GamePaths.LocalizeTextPath(config.PrimaryLanguage).Replace('/', Path.DirectorySeparatorChar),
                    Path.GetDirectoryName(relative) ?? "");

                try
                {
                    var result = merger.MergeFile(enFile, koFile, outSubDir);
                    totalMerged += result.MergedCount;
                    totalFiles++;
                    if (verbose) Console.WriteLine($"  {relative}: {result.MergedCount}/{result.TotalEntries} merged");
                }
                catch (Exception ex)
                {
                    Console.WriteLine($"  SKIP {relative}: {ex.Message}");
                }
            }
            Console.WriteLine($"  {totalFiles} files processed, {totalMerged} entries merged");

            // 3. Pack
            Console.WriteLine("=== Creating mod PAK ===");
            var pakOutput = Path.Combine(workDir, GamePaths.ModFileName);
            repak.Pack(mergedDir, pakOutput);
            Console.WriteLine($"  Created: {pakOutput}");

            // 4. Install
            Console.WriteLine("=== Installing ===");
            var modsDir = GamePaths.ModsDir(gameDir);
            Directory.CreateDirectory(modsDir);
            File.Copy(pakOutput, GamePaths.ModPakPath(gameDir), overwrite: true);
            Console.WriteLine($"  Installed to: {GamePaths.ModPakPath(gameDir)}");

            Console.WriteLine("\nDone! Start the game to see dual subtitles.");
        }, gameDirOpt, configOpt, aesKeyOpt, verboseOpt);

        return cmd;
    }
}
