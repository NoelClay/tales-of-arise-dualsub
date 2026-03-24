# Tales of Arise Dual Subtitle Mod — C# Redesign Spec

## Overview

A C# CLI tool that generates a dual-subtitle mod for Tales of Arise (Steam/Windows). Reads English and Korean `.uasset` StringDictionary files from the game's PAK archives, merges text entries, and produces a mod `.pak` file that displays both languages simultaneously.

Replaces the previous Python/.locres approach. Game text is stored in Bandai Namco's custom `StringDictionary` format (UE4 NormalExport with `StrPropertyData` + `TextPropertyData`), not standard `.locres` or DataTable.

**Goal:** English audio + English subtitles + Korean subtitles displayed together.

**Constraints:**
- No copyrighted game data distributed (tool-only)
- Must not break subtitle rendering
- Windows-only (Steam version)
- Open-source (MIT), hosted on GitHub

## Architecture

```
[PAK files (AES encrypted)]
        │
        ▼  repak unpack (AES key)
[en-US .uasset/.uexp]  [ko-KR .uasset/.uexp]
        │                       │
        └──────┬────────────────┘
               ▼
    [DualSub C# CLI]
    ├─ UAssetAPI: parse DataTable
    ├─ Match keys, merge en/ko text
    ├─ Write merged .uasset/.uexp
    └─ repak pack → mod PAK
               │
               ▼
    [~mods/TalesOfArise_DualSub_P.pak]
```

### Pipeline Steps

1. **Extract** — Call `repak` with AES key to unpack `en-US` and `ko-KR` text files from all 4 PAK chunks
2. **Merge** — For each matching `.uasset/.uexp` pair, parse with UAssetAPI, find text properties in DataTable rows, merge en+ko text per classification rules
3. **Pack** — Call `repak pack` to create an unencrypted mod PAK with merged files at the `en-US` path
4. **Install** — Copy mod PAK to `Arise/Content/Paks/~mods/`

### AES Key

```
0x61FC71A1376A29598393E2BFB976B275705F460E29399CFD1F9C060C8CD6CE40
```

Stored in `config/default.yaml`. User can override via `--aes-key` flag.

## Game Text File Structure

### Verified via Spike (2026-03-24)

**EngineVersion: `VER_UE4_20`** — binary equality confirmed.

### File Locations (verified via repak)

| Category | Path Pattern | Count per lang | Example |
|----------|-------------|----------------|---------|
| Battle | `Localize/Text/<lang>/Release/Arise/String/Battle/` | ~8 files | Btl_Arts, STR_BATTLE |
| System | `Localize/Text/<lang>/Release/Arise/String/System/` | ~9 files | STR_SYSTEM, STR_MENU |
| Game | `Localize/Text/<lang>/Release/Arise/String/Game/` | varies | ItemDatabase, QuestGuide |
| MessageData | `Localize/Text/<lang>/Release/Arise/String/MessageData/` | varies | MSG_MEP_*, STR_EVENT_* |
| Platform | `Localize/Text/<lang>/Platforms/ForSteam/String/` | ~10 files | STR_SYSTEM_STEAM |

Total: ~1,625 `.uasset` + ~1,625 `.uexp` = ~3,250 files per language.
Languages: en-US, ko-KR (12 total, we use these 2).
PAK chunks: text files are spread across pakchunk0 through pakchunk3. Extract from all 4.

### StringDictionary Export Format (verified via UAssetAPI spike)

Each `.uasset/.uexp` pair contains multiple `NormalExport` objects named `StringDictionaryData_N`.
Each export has exactly **2 properties**:

```csharp
Export: StringDictionaryData_30 (2 properties)
  [0] StrPropertyData   Name="Id"   Value="ESCAPE_SUCCESS"      // text key
  [1] TextPropertyData  Name="Text" CultureInvariantString="You fled."  // EN
  [1] TextPropertyData  Name="Text" CultureInvariantString="도망쳤다…"   // KO (same structure)
```

- **Property type for text: `TextPropertyData`** (NOT `StrPropertyData`)
- **Text value is in `CultureInvariantString`** (type `FString`)
- **Property type for key: `StrPropertyData`**
- FString auto-detects encoding: ASCII for English, UTF-16-LE for Korean/merged

### Merge Method (verified via spike)

```csharp
// Read CultureInvariantString
string enText = textProp.CultureInvariantString?.ToString() ?? "";
// Set merged text
textProp.CultureInvariantString = FString.FromString($"{enText}\n{koText}");
// Save — UAssetAPI handles .uasset header recalculation + .uexp reserialization
enAsset.Write(outputPath);
```

**Spike result:** 16 entries merged, saved, re-loaded, verified. EN .uexp 6,635B → merged 7,064B.

### .uasset Header Note

The `.uasset` header size is identical between en-US and ko-KR for the same file. However, after merging, UAssetAPI's `Write()` recalculates internal offsets (export table, bulk data offset, etc.) automatically. **Do NOT copy .uasset unchanged** — always use `UAsset.Write()` which outputs both .uasset and .uexp correctly.

### Font Risk

When running in English locale, Korean glyphs may render as tofu (□□□). This is deferred — test in-game first. If tofu appears, font override via mod PAK will be needed as a follow-up.

## Text Merge Strategy

### Merge Rules

| Rule | Format | Use Case |
|------|--------|----------|
| `dual_line` | `"English text\nKorean text"` | Dialogue, descriptions, battle text |
| `single_line` | `"English / Korean"` | Item names, character names |
| `secondary_only` | `"Korean"` | Space-constrained UI (if needed) |

Default: `dual_line` for all files. Override per path pattern in YAML config.

### Classification

Based on file path (not DataTable key):
```yaml
rules:
  "*/String/Battle/*": dual_line
  "*/String/System/*": dual_line
  "*/String/Game/*": dual_line
  "*/String/MessageData/*": dual_line
  # Override specific files if needed
```

### Edge Cases

- Empty text: keep empty
- Key exists in en-US only: keep English
- Key exists in ko-KR only: keep Korean
- Text contains `\n`: use `\n━━━\n` as separator
- Text contains format tags like `{ITEM}`: preserve as-is in both lines

## Project Structure

```
tales-of-arise-dualsub/
├── src/
│   └── DualSub/
│       ├── DualSub.csproj
│       ├── Program.cs              # CLI entry (System.CommandLine)
│       ├── Commands/
│       │   ├── ExtractCommand.cs   # repak unpack wrapper
│       │   ├── MergeCommand.cs     # orchestrates merge pipeline
│       │   ├── PackCommand.cs      # repak pack wrapper
│       │   ├── InstallCommand.cs   # copy PAK to ~mods/
│       │   ├── UninstallCommand.cs # remove PAK from ~mods/
│       │   └── AllCommand.cs       # runs extract→merge→pack→install
│       ├── Core/
│       │   ├── UAssetMerger.cs     # UAssetAPI DataTable parse + merge
│       │   ├── TextMerger.cs       # string merge logic (dual_line etc.)
│       │   ├── Classifier.cs       # path → merge rule
│       │   └── Config.cs           # YAML config
│       └── Infrastructure/
│           ├── RepakRunner.cs      # repak CLI wrapper
│           └── GamePaths.cs        # game directory structure constants
├── tests/
│   └── DualSub.Tests/
│       ├── DualSub.Tests.csproj
│       ├── TextMergerTests.cs
│       ├── ClassifierTests.cs
│       └── UAssetMergerTests.cs
├── config/
│   └── default.yaml
├── docs/
├── LICENSE
├── README.md
└── DualSub.sln
```

### Dependencies

- `UAssetAPI` — local project reference (`C:\Users\noel\Documents\GitHub\UAssetAPI\UAssetAPI\UAssetAPI.csproj`)
- `YamlDotNet` — YAML config loading (NuGet)
- `System.CommandLine` — CLI argument parsing (NuGet)
- `xunit` + `xunit.runner.visualstudio` — testing (NuGet)

### Build

```bash
# .NET 8.0 SDK at C:\Users\noel\.dotnet\dotnet.exe
dotnet build src/DualSub/DualSub.csproj
dotnet publish -c Release -r win-x64 --self-contained false
```

Target: .NET 8.0. SDK installed at `C:\Users\noel\.dotnet\`.

## CLI Interface

```bash
# Full pipeline (most common usage)
dualsub all --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise"

# Individual steps
dualsub extract --game-dir "D:\..." --output ./extracted
dualsub merge --input ./extracted --output ./merged --config config/default.yaml
dualsub pack --input ./merged --output ./TalesOfArise_DualSub_P.pak
dualsub install --pak ./TalesOfArise_DualSub_P.pak --game-dir "D:\..."
dualsub uninstall --game-dir "D:\..."

# Options
--aes-key <key>       # override AES key (default: from config)
--primary <lang>      # primary language (default: en-US)
--secondary <lang>    # secondary language (default: ko-KR)
--separator <str>     # line separator (default: \n)
--verbose             # detailed logging
```

## External Tool: repak

Path: `C:\Users\noel\Downloads\repak\repak.exe`

Commands used:
```bash
# List files
repak -a <key> list <pak>

# Extract specific files
repak -a <key> unpack -f -o <output> -i <include_pattern> <pak>

# Pack directory into PAK
repak pack -o <output.pak> <directory>
```

The tool locates repak via PATH or config. Bundling repak is not needed (user already has it).

## Error Handling

| Scenario | Behavior |
|----------|----------|
| repak not found | Error with download link |
| AES key invalid | Error with instructions to get key |
| Game directory not found | Error with path suggestion |
| .uasset parse failure | Skip file, log warning, continue |
| Key mismatch (en has key ko doesn't) | Keep original text, log |
| UAssetAPI version mismatch | Error with required UE version |

## Success Criteria

1. All game text files (~1,625) successfully merged with dual en/ko text
2. Mod PAK loads in-game without crashes
3. Dialogue displays both English and Korean lines
4. Battle/system text displays in readable dual format
5. Single command (`dualsub all --game-dir ...`) does everything
6. No game data in repository (tool-only distribution)
