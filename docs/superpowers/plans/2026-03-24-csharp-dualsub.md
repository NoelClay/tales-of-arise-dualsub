# Tales of Arise Dual Subtitle Mod (C#) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a C# CLI tool that extracts en-US/ko-KR `.uasset` text files from Tales of Arise PAK archives, merges them into dual-subtitle format, and packages a mod PAK.

**Architecture:** Pipeline of extract→merge→pack→install. `repak` handles PAK I/O. `UAssetAPI` handles `.uasset` parsing. Text merging operates on `TextPropertyData.CultureInvariantString` within `NormalExport` objects. CLI uses `System.CommandLine`.

**Tech Stack:** .NET 8.0, UAssetAPI (local project ref), YamlDotNet, System.CommandLine, xunit

**Spec:** `docs/superpowers/specs/2026-03-24-dualsub-csharp-redesign.md`

**Project root:** `C:\Users\noel\Documents\GitHub\tales-of-arise-dualsub`

**dotnet:** `C:\Users\noel\.dotnet\dotnet.exe`

**UAssetAPI:** `C:\Users\noel\Documents\GitHub\UAssetAPI\UAssetAPI\UAssetAPI.csproj`

**repak:** `C:\Users\noel\Downloads\repak\repak.exe`

**Sample files:** `samples\Arise\Content\Localize\Text\{en-US,ko-KR}\Release\Arise\String\Battle\STR_BATTLE.{uasset,uexp}`

---

## Pre-Task: Remove old Python code

- [ ] Delete `dualsub/` directory (old Python code)
- [ ] Delete `tests/` directory (old Python tests)
- [ ] Delete `pyproject.toml`, `requirements.txt`
- [ ] Keep: `config/`, `docs/`, `LICENSE`, `README.md`, `.gitignore`, `samples/`, `spike/`, `aes_key.txt`
- [ ] Commit: `git commit -m "chore: remove old Python code, replaced by C# implementation"`

---

## File Map

| File | Responsibility |
|------|---------------|
| `DualSub.sln` | Solution file |
| `src/DualSub/DualSub.csproj` | Project file with UAssetAPI ref + NuGet deps |
| `src/DualSub/Program.cs` | CLI entry point, command registration |
| `src/DualSub/Core/TextMerger.cs` | Pure string merge logic (dual_line, single_line, secondary_only) |
| `src/DualSub/Core/Classifier.cs` | File path → merge rule mapping |
| `src/DualSub/Core/Config.cs` | YAML config loading |
| `src/DualSub/Core/UAssetMerger.cs` | Parse .uasset, extract Id/Text, call TextMerger, write result |
| `src/DualSub/Infrastructure/RepakRunner.cs` | Wraps repak CLI (extract, pack) |
| `src/DualSub/Infrastructure/GamePaths.cs` | Constants for game directory structure |
| `src/DualSub/Commands/AllCommand.cs` | Full pipeline: extract→merge→pack→install |
| `tests/DualSub.Tests/DualSub.Tests.csproj` | Test project |
| `tests/DualSub.Tests/TextMergerTests.cs` | TextMerger unit tests |
| `tests/DualSub.Tests/ClassifierTests.cs` | Classifier unit tests |
| `tests/DualSub.Tests/UAssetMergerTests.cs` | Integration tests with sample .uasset files |
| `config/default.yaml` | Default settings (AES key, languages, merge rules) |

---

## Task 1: Project Scaffolding

**Files:**
- Delete: `dualsub/`, `tests/`, `pyproject.toml`, `requirements.txt`
- Create: `DualSub.sln`, `src/DualSub/DualSub.csproj`, `src/DualSub/Program.cs`, `tests/DualSub.Tests/DualSub.Tests.csproj`
- Modify: `config/default.yaml`, `.gitignore`

- [ ] **Step 1: Remove old Python code**

```powershell
Remove-Item -Recurse -Force dualsub, tests, pyproject.toml, requirements.txt
```

- [ ] **Step 2: Create `src/DualSub/DualSub.csproj`**

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net8.0</TargetFramework>
    <RootNamespace>DualSub</RootNamespace>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>
  <ItemGroup>
    <ProjectReference Include="..\..\..\UAssetAPI\UAssetAPI\UAssetAPI.csproj" />
    <PackageReference Include="System.CommandLine" Version="2.0.0-beta4.22272.1" />
    <PackageReference Include="YamlDotNet" Version="16.*" />
  </ItemGroup>
</Project>
```

- [ ] **Step 3: Create `src/DualSub/Program.cs` (minimal)**

```csharp
using System.CommandLine;

var rootCommand = new RootCommand("DualSub - Tales of Arise dual subtitle mod generator");
rootCommand.SetHandler(() => Console.WriteLine("Use a subcommand. Try --help."));
return await rootCommand.InvokeAsync(args);
```

- [ ] **Step 4: Create `tests/DualSub.Tests/DualSub.Tests.csproj`**

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>
  <ItemGroup>
    <ProjectReference Include="..\..\src\DualSub\DualSub.csproj" />
    <PackageReference Include="xunit" Version="2.*" />
    <PackageReference Include="xunit.runner.visualstudio" Version="2.*" />
    <PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.*" />
  </ItemGroup>
</Project>
```

- [ ] **Step 5: Create `DualSub.sln`**

```powershell
dotnet new sln --name DualSub
dotnet sln add src/DualSub/DualSub.csproj
dotnet sln add tests/DualSub.Tests/DualSub.Tests.csproj
```

- [ ] **Step 6: Update `config/default.yaml`**

```yaml
aes_key: "0x61FC71A1376A29598393E2BFB976B275705F460E29399CFD1F9C060C8CD6CE40"
primary_language: en-US
secondary_language: ko-KR
default_rule: dual_line
separator: "\n"
multiline_separator: "\n━━━\n"
item_separator: " / "
repak_path: "C:\\Users\\noel\\Downloads\\repak\\repak.exe"
rules: {}
```

- [ ] **Step 7: Update `.gitignore`**

Append:
```
bin/
obj/
*.user
spike/bin/
spike/obj/
```

- [ ] **Step 8: Build and verify**

Run: `dotnet build DualSub.sln`
Expected: Build succeeded

- [ ] **Step 9: Commit**

```bash
git add -A
git commit -m "chore: scaffold C# project with UAssetAPI, remove old Python code"
```

---

## Task 2: TextMerger (pure string logic)

**Files:**
- Create: `src/DualSub/Core/TextMerger.cs`
- Test: `tests/DualSub.Tests/TextMergerTests.cs`

- [ ] **Step 1: Write tests**

```csharp
// tests/DualSub.Tests/TextMergerTests.cs
using DualSub.Core;

namespace DualSub.Tests;

public class TextMergerTests
{
    [Fact]
    public void DualLine_MergesWithNewline()
    {
        var result = TextMerger.Merge("Hello", "안녕", MergeRule.DualLine, "\n", "\n━━━\n", " / ");
        Assert.Equal("Hello\n안녕", result);
    }

    [Fact]
    public void SingleLine_MergesWithSlash()
    {
        var result = TextMerger.Merge("Sword", "검", MergeRule.SingleLine, "\n", "\n━━━\n", " / ");
        Assert.Equal("Sword / 검", result);
    }

    [Fact]
    public void SecondaryOnly_ReturnsSecondary()
    {
        var result = TextMerger.Merge("OK", "확인", MergeRule.SecondaryOnly, "\n", "\n━━━\n", " / ");
        Assert.Equal("확인", result);
    }

    [Fact]
    public void SecondaryOnly_FallsToPrimary_WhenSecondaryEmpty()
    {
        var result = TextMerger.Merge("OK", "", MergeRule.SecondaryOnly, "\n", "\n━━━\n", " / ");
        Assert.Equal("OK", result);
    }

    [Fact]
    public void BothEmpty_ReturnsEmpty()
    {
        var result = TextMerger.Merge("", "", MergeRule.DualLine, "\n", "\n━━━\n", " / ");
        Assert.Equal("", result);
    }

    [Fact]
    public void PrimaryOnly_ReturnsPrimary()
    {
        var result = TextMerger.Merge("Hello", "", MergeRule.DualLine, "\n", "\n━━━\n", " / ");
        Assert.Equal("Hello", result);
    }

    [Fact]
    public void SecondaryOnlyKey_ReturnsSecondary()
    {
        var result = TextMerger.Merge("", "안녕", MergeRule.DualLine, "\n", "\n━━━\n", " / ");
        Assert.Equal("안녕", result);
    }

    [Fact]
    public void MultilineSource_UsesVisualSeparator()
    {
        var result = TextMerger.Merge("Line1\nLine2", "줄1\n줄2", MergeRule.DualLine, "\n", "\n━━━\n", " / ");
        Assert.Equal("Line1\nLine2\n━━━\n줄1\n줄2", result);
    }

    [Fact]
    public void SameText_NoMerge()
    {
        var result = TextMerger.Merge("ITEM", "ITEM", MergeRule.DualLine, "\n", "\n━━━\n", " / ");
        Assert.Equal("ITEM", result);
    }
}
```

- [ ] **Step 2: Run tests, verify fail**

Run: `dotnet test tests/DualSub.Tests/`
Expected: FAIL (TextMerger not found)

- [ ] **Step 3: Implement**

```csharp
// src/DualSub/Core/TextMerger.cs
namespace DualSub.Core;

public enum MergeRule { DualLine, SingleLine, SecondaryOnly }

public static class TextMerger
{
    public static string Merge(string primary, string secondary, MergeRule rule,
        string separator, string multilineSeparator, string itemSeparator)
    {
        if (string.IsNullOrEmpty(primary) && string.IsNullOrEmpty(secondary))
            return "";

        if (rule == MergeRule.SecondaryOnly)
            return !string.IsNullOrEmpty(secondary) ? secondary : primary;

        if (string.IsNullOrEmpty(secondary)) return primary;
        if (string.IsNullOrEmpty(primary)) return secondary;
        if (primary == secondary) return primary;

        if (rule == MergeRule.SingleLine)
            return $"{primary}{itemSeparator}{secondary}";

        // DualLine
        if (primary.Contains('\n') || secondary.Contains('\n'))
            return $"{primary}{multilineSeparator}{secondary}";

        return $"{primary}{separator}{secondary}";
    }
}
```

- [ ] **Step 4: Run tests, verify pass**

Run: `dotnet test tests/DualSub.Tests/`
Expected: 9 passed

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: add TextMerger with dual_line, single_line, secondary_only rules"
```

---

## Task 3: Classifier (path → merge rule)

**Files:**
- Create: `src/DualSub/Core/Classifier.cs`
- Test: `tests/DualSub.Tests/ClassifierTests.cs`

- [ ] **Step 1: Write tests**

```csharp
// tests/DualSub.Tests/ClassifierTests.cs
using DualSub.Core;

namespace DualSub.Tests;

public class ClassifierTests
{
    [Fact]
    public void DefaultRule_WhenNoMatch()
    {
        var c = new Classifier(new Dictionary<string, MergeRule>(), MergeRule.DualLine);
        Assert.Equal(MergeRule.DualLine, c.Classify("some/random/path.uasset"));
    }

    [Fact]
    public void MatchesPattern()
    {
        var rules = new Dictionary<string, MergeRule>
        {
            ["*/Battle/*"] = MergeRule.SingleLine,
            ["*/System/*"] = MergeRule.SecondaryOnly,
        };
        var c = new Classifier(rules, MergeRule.DualLine);
        Assert.Equal(MergeRule.SingleLine, c.Classify("Arise/String/Battle/STR_BATTLE.uasset"));
        Assert.Equal(MergeRule.SecondaryOnly, c.Classify("Arise/String/System/STR_MENU.uasset"));
        Assert.Equal(MergeRule.DualLine, c.Classify("Arise/String/Game/Items.uasset"));
    }
}
```

- [ ] **Step 2: Run tests, verify fail**

- [ ] **Step 3: Implement**

```csharp
// src/DualSub/Core/Classifier.cs
using System.Text.RegularExpressions;

namespace DualSub.Core;

public class Classifier
{
    private readonly List<(Regex Pattern, MergeRule Rule)> _rules;
    private readonly MergeRule _defaultRule;

    public Classifier(Dictionary<string, MergeRule> rules, MergeRule defaultRule)
    {
        _defaultRule = defaultRule;
        _rules = rules.Select(kv =>
        {
            var pattern = "^" + Regex.Escape(kv.Key).Replace("\\*", ".*") + "$";
            return (new Regex(pattern, RegexOptions.IgnoreCase), kv.Value);
        }).ToList();
    }

    public MergeRule Classify(string filePath)
    {
        var normalized = filePath.Replace('\\', '/');
        foreach (var (pattern, rule) in _rules)
            if (pattern.IsMatch(normalized))
                return rule;
        return _defaultRule;
    }
}
```

- [ ] **Step 4: Run tests, verify pass**

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: add Classifier for path-based merge rule matching"
```

---

## Task 4: Config (YAML loading)

**Files:**
- Create: `src/DualSub/Core/Config.cs`

- [ ] **Step 1: Implement**

```csharp
// src/DualSub/Core/Config.cs
using YamlDotNet.Serialization;
using YamlDotNet.Serialization.NamingConventions;

namespace DualSub.Core;

public class AppConfig
{
    public string AesKey { get; set; } = "";
    public string PrimaryLanguage { get; set; } = "en-US";
    public string SecondaryLanguage { get; set; } = "ko-KR";
    public string DefaultRule { get; set; } = "dual_line";
    public string Separator { get; set; } = "\n";
    public string MultilineSeparator { get; set; } = "\n━━━\n";
    public string ItemSeparator { get; set; } = " / ";
    public string RepakPath { get; set; } = "repak";
    public Dictionary<string, string> Rules { get; set; } = new();

    public MergeRule GetDefaultMergeRule() => ParseRule(DefaultRule);

    public Dictionary<string, MergeRule> GetClassifierRules() =>
        Rules.ToDictionary(kv => kv.Key, kv => ParseRule(kv.Value));

    private static MergeRule ParseRule(string s) => s switch
    {
        "single_line" => MergeRule.SingleLine,
        "secondary_only" => MergeRule.SecondaryOnly,
        _ => MergeRule.DualLine,
    };

    public static AppConfig Load(string? path = null)
    {
        path ??= Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "config", "default.yaml");
        if (!File.Exists(path))
            return new AppConfig();

        var yaml = File.ReadAllText(path);
        var deserializer = new DeserializerBuilder()
            .WithNamingConvention(UnderscoredNamingConvention.Instance)
            .IgnoreUnmatchedProperties()
            .Build();
        return deserializer.Deserialize<AppConfig>(yaml) ?? new AppConfig();
    }
}
```

- [ ] **Step 2: Build**

Run: `dotnet build DualSub.sln`
Expected: Build succeeded

- [ ] **Step 3: Commit**

```bash
git add -A && git commit -m "feat: add Config for YAML settings loading"
```

---

## Task 5: UAssetMerger (core merge engine)

**Files:**
- Create: `src/DualSub/Core/UAssetMerger.cs`
- Test: `tests/DualSub.Tests/UAssetMergerTests.cs`

- [ ] **Step 1: Write integration test using sample files**

```csharp
// tests/DualSub.Tests/UAssetMergerTests.cs
using DualSub.Core;

namespace DualSub.Tests;

public class UAssetMergerTests
{
    private static readonly string SamplesRoot = Path.GetFullPath(
        Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "..", "..", "samples",
            "Arise", "Content", "Localize", "Text"));

    [Fact]
    public void MergeFile_ProducesDualText()
    {
        var enPath = Path.Combine(SamplesRoot, "en-US", "Release", "Arise", "String", "Battle", "STR_BATTLE.uasset");
        var koPath = Path.Combine(SamplesRoot, "ko-KR", "Release", "Arise", "String", "Battle", "STR_BATTLE.uasset");

        if (!File.Exists(enPath)) return; // skip if samples not present

        var outDir = Path.Combine(Path.GetTempPath(), "dualsub_test_" + Guid.NewGuid().ToString("N")[..8]);
        Directory.CreateDirectory(outDir);

        try
        {
            var merger = new UAssetMerger(new TextMerger_Adapter(MergeRule.DualLine, "\n", "\n━━━\n", " / "));
            var result = merger.MergeFile(enPath, koPath, outDir);

            Assert.True(result.MergedCount > 0);
            Assert.True(File.Exists(Path.Combine(outDir, "STR_BATTLE.uasset")));
            Assert.True(File.Exists(Path.Combine(outDir, "STR_BATTLE.uexp")));

            // Verify merged content can be re-read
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
                            if (text.Contains("\n") && text.Contains("도")) foundDual = true;
                        }
                    }
                }
            }
            Assert.True(foundDual, "Should find at least one dual-language entry");
        }
        finally
        {
            Directory.Delete(outDir, true);
        }
    }
}

// Simple adapter to pass merge settings
public class TextMerger_Adapter
{
    public MergeRule Rule { get; }
    public string Sep { get; }
    public string MultiSep { get; }
    public string ItemSep { get; }
    public TextMerger_Adapter(MergeRule rule, string sep, string multiSep, string itemSep)
    { Rule = rule; Sep = sep; MultiSep = multiSep; ItemSep = itemSep; }
}
```

- [ ] **Step 2: Run tests, verify fail**

- [ ] **Step 3: Implement**

```csharp
// src/DualSub/Core/UAssetMerger.cs
using UAssetAPI;
using UAssetAPI.ExportTypes;
using UAssetAPI.PropertyTypes.Objects;
using UAssetAPI.UnrealTypes;

namespace DualSub.Core;

public record MergeResult(string FilePath, int TotalEntries, int MergedCount, int SkippedCount);

public class UAssetMerger
{
    private readonly TextMerger_Adapter _settings;

    public UAssetMerger(TextMerger_Adapter settings)
    {
        _settings = settings;
    }

    public MergeResult MergeFile(string enAssetPath, string koAssetPath, string outputDir)
    {
        var enAsset = new UAsset(enAssetPath, EngineVersion.VER_UE4_20);
        var koAsset = new UAsset(koAssetPath, EngineVersion.VER_UE4_20);

        // Build KO lookup: Id → CultureInvariantString
        var koTexts = new Dictionary<string, string>();
        foreach (var export in koAsset.Exports)
        {
            if (export is NormalExport ne)
            {
                // Find Id and Text by NAME, not position — works for both StringDictionary and MessageData formats
                var idProp = ne.Data.OfType<StrPropertyData>().FirstOrDefault(p => p.Name.ToString() == "Id");
                var textProp = ne.Data.OfType<TextPropertyData>().FirstOrDefault(p => p.Name.ToString() == "Text");
                if (idProp != null && textProp != null)
                    koTexts[idProp.Value.Value] = textProp.CultureInvariantString?.ToString() ?? "";
            }
        }

        int total = 0, merged = 0, skipped = 0;

        foreach (var export in enAsset.Exports)
        {
            if (export is not NormalExport ne) continue;
            // Find Id and Text by NAME — works for StringDictionary (pos 0,1) and MessageData (pos 3,4)
            var enId = ne.Data.OfType<StrPropertyData>().FirstOrDefault(p => p.Name.ToString() == "Id");
            var enText = ne.Data.OfType<TextPropertyData>().FirstOrDefault(p => p.Name.ToString() == "Text");
            if (enId == null || enText == null) continue;

            total++;
            string enStr = enText.CultureInvariantString?.ToString() ?? "";
            string id = enId.Value.Value;

            if (koTexts.TryGetValue(id, out var koStr))
            {
                string result = TextMerger.Merge(enStr, koStr,
                    _settings.Rule, _settings.Sep, _settings.MultiSep, _settings.ItemSep);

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
```

- [ ] **Step 4: Run tests, verify pass**

Run: `dotnet test tests/DualSub.Tests/`
Expected: All passed

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: add UAssetMerger for .uasset StringDictionary text merging"
```

---

## Task 6: RepakRunner + GamePaths (infrastructure)

**Files:**
- Create: `src/DualSub/Infrastructure/RepakRunner.cs`, `src/DualSub/Infrastructure/GamePaths.cs`

- [ ] **Step 1: Implement GamePaths**

```csharp
// src/DualSub/Infrastructure/GamePaths.cs
namespace DualSub.Infrastructure;

public static class GamePaths
{
    public const string PaksSubPath = @"Arise\Content\Paks";
    public const string ModsSubPath = @"Arise\Content\Paks\~mods";
    public const string ModFileName = "TalesOfArise_DualSub_P.pak";
    public static readonly string[] PakChunks = {
        "pakchunk0-WindowsNoEditor.pak",
        "pakchunk1-WindowsNoEditor.pak",
        "pakchunk2-WindowsNoEditor.pak",
        "pakchunk3-WindowsNoEditor.pak"
    };

    public static string LocalizeTextPath(string lang) => $"Arise/Content/Localize/Text/{lang}";

    public static string PaksDir(string gameDir) => Path.Combine(gameDir, PaksSubPath);
    public static string ModsDir(string gameDir) => Path.Combine(gameDir, ModsSubPath);
    public static string ModPakPath(string gameDir) => Path.Combine(ModsDir(gameDir), ModFileName);
}
```

- [ ] **Step 2: Implement RepakRunner**

```csharp
// src/DualSub/Infrastructure/RepakRunner.cs
using System.Diagnostics;

namespace DualSub.Infrastructure;

public class RepakRunner
{
    private readonly string _repakPath;
    private readonly string _aesKey;

    public RepakRunner(string repakPath, string aesKey)
    {
        _repakPath = repakPath;
        _aesKey = aesKey;
    }

    public void Extract(string pakPath, string outputDir, string includePattern)
    {
        Run($"-a {_aesKey} unpack -f -o \"{outputDir}\" -i \"{includePattern}\" \"{pakPath}\"");
    }

    public void Pack(string inputDir, string outputPak)
    {
        Run($"pack \"{inputDir}\" \"{outputPak}\"");
    }

    private void Run(string arguments)
    {
        var psi = new ProcessStartInfo(_repakPath, arguments)
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true,
        };
        var proc = Process.Start(psi) ?? throw new Exception("Failed to start repak");
        proc.WaitForExit(300_000);
        if (proc.ExitCode != 0)
        {
            var err = proc.StandardError.ReadToEnd();
            throw new Exception($"repak failed (exit {proc.ExitCode}): {err}");
        }
    }
}
```

- [ ] **Step 3: Build**

Run: `dotnet build DualSub.sln`

- [ ] **Step 4: Commit**

```bash
git add -A && git commit -m "feat: add RepakRunner and GamePaths infrastructure"
```

---

## Task 7: AllCommand (full pipeline CLI)

**Files:**
- Create: `src/DualSub/Commands/AllCommand.cs`
- Modify: `src/DualSub/Program.cs`

- [ ] **Step 1: Implement AllCommand**

```csharp
// src/DualSub/Commands/AllCommand.cs
using System.CommandLine;
using DualSub.Core;
using DualSub.Infrastructure;

namespace DualSub.Commands;

public static class AllCommand
{
    public static Command Create()
    {
        var gameDirArg = new Option<string>("--game-dir", "Game installation directory") { IsRequired = true };
        var configOpt = new Option<string?>("--config", "YAML config path");
        var aesKeyOpt = new Option<string?>("--aes-key", "AES key override");
        var verboseOpt = new Option<bool>("--verbose", "Verbose output");

        var cmd = new Command("all", "Extract, merge, pack, and install dual subtitles")
        { gameDirArg, configOpt, aesKeyOpt, verboseOpt };

        cmd.SetHandler(async (string gameDir, string? configPath, string? aesKey, bool verbose) =>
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
                catch (Exception ex) { if (verbose) Console.WriteLine($"    {ex.Message}"); }
            }

            // 2. Merge
            Console.WriteLine("=== Merging text files ===");
            var classifier = new Classifier(config.GetClassifierRules(), config.GetDefaultMergeRule());

            var enRoot = Path.Combine(extractDir, GamePaths.LocalizeTextPath(config.PrimaryLanguage).Replace('/', Path.DirectorySeparatorChar));
            var koRoot = Path.Combine(extractDir, GamePaths.LocalizeTextPath(config.SecondaryLanguage).Replace('/', Path.DirectorySeparatorChar));

            if (!Directory.Exists(enRoot)) { Console.Error.WriteLine($"No extracted EN files at {enRoot}"); return; }

            var enFiles = Directory.GetFiles(enRoot, "*.uasset", SearchOption.AllDirectories);
            int totalMerged = 0, totalFiles = 0;

            foreach (var enFile in enFiles)
            {
                var relative = Path.GetRelativePath(enRoot, enFile);
                var koFile = Path.Combine(koRoot, relative);
                if (!File.Exists(koFile)) continue;

                var rule = classifier.Classify(relative);
                var settings = new TextMerger_Adapter(rule, config.Separator, config.MultilineSeparator, config.ItemSeparator);
                var merger = new UAssetMerger(settings);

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
            Console.WriteLine($"  {totalFiles} files, {totalMerged} entries merged");

            // 3. Pack
            Console.WriteLine("=== Creating mod PAK ===");
            var pakOutput = Path.Combine(workDir, GamePaths.ModFileName);
            repak.Pack(mergedDir, pakOutput);

            // 4. Install
            Console.WriteLine("=== Installing ===");
            var modsDir = GamePaths.ModsDir(gameDir);
            Directory.CreateDirectory(modsDir);
            File.Copy(pakOutput, GamePaths.ModPakPath(gameDir), overwrite: true);
            Console.WriteLine($"  Installed to {GamePaths.ModPakPath(gameDir)}");

            Console.WriteLine("\nDone! Start the game to see dual subtitles.");
        }, gameDirArg, configOpt, aesKeyOpt, verboseOpt);

        return cmd;
    }
}
```

- [ ] **Step 2: Update Program.cs**

```csharp
// src/DualSub/Program.cs
using System.CommandLine;
using DualSub.Commands;

var rootCommand = new RootCommand("DualSub - Tales of Arise dual subtitle mod generator");
rootCommand.AddCommand(AllCommand.Create());

// Uninstall
var uninstallCmd = new Command("uninstall", "Remove dual subtitle mod");
var gameDir2 = new Option<string>("--game-dir") { IsRequired = true };
uninstallCmd.AddOption(gameDir2);
uninstallCmd.SetHandler((string gd) =>
{
    var path = DualSub.Infrastructure.GamePaths.ModPakPath(gd);
    if (File.Exists(path)) { File.Delete(path); Console.WriteLine("Mod removed."); }
    else Console.WriteLine("No mod found.");
}, gameDir2);
rootCommand.AddCommand(uninstallCmd);

return await rootCommand.InvokeAsync(args);
```

- [ ] **Step 3: Build**

Run: `dotnet build DualSub.sln`
Expected: Build succeeded

- [ ] **Step 4: Commit**

```bash
git add -A && git commit -m "feat: add AllCommand with full extract→merge→pack→install pipeline"
```

---

## Task 8: End-to-End Test with Sample Files

**Files:**
- Run integration test with real sample files already in `samples/`

- [ ] **Step 1: Run all tests**

Run: `dotnet test DualSub.sln --verbosity normal`
Expected: All tests pass (TextMerger: 9, Classifier: 2, UAssetMerger: 1)

- [ ] **Step 2: Manual test with sample files**

```powershell
dotnet run --project src/DualSub -- all --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise" --verbose
```

Verify:
- Extraction produces files in temp dir
- Merge processes files without errors
- PAK is created
- PAK is installed to `~mods/`

- [ ] **Step 3: Commit any fixes**

---

## Task 9: README Update

- [ ] **Step 1: Update README.md**

Update to reflect C# tool usage:
- Prerequisites: .NET 8.0, repak
- Build: `dotnet build`
- Usage: `dotnet run --project src/DualSub -- all --game-dir "..."`
- How it works
- Legal notice

- [ ] **Step 2: Commit**

```bash
git add README.md && git commit -m "docs: update README for C# implementation"
```
