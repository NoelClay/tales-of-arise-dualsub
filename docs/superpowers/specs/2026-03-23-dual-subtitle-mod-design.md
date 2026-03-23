# Tales of Arise Dual Subtitle Mod - Design Spec

## Overview

A Python CLI tool that generates a dual-subtitle mod for Tales of Arise (Steam/Windows). The mod displays both English and Korean subtitles simultaneously during gameplay. The tool extracts localization data from user-owned game files, merges them, and produces a mod `.pak` file.

**Goal:** English audio + English subtitles + Korean subtitles displayed together, enabling language learning and accessibility.

**Constraints:**
- No copyrighted game data distributed (tool-only distribution)
- Must not break existing subtitle rendering (no garbled text, encoding issues, or layout overflow)
- Windows-only target (Steam version of Tales of Arise)
- Open-source (MIT license), hosted on GitHub

## Architecture

### Three-Stage Workflow

```
Stage 0: Discovery (One-time, before first release)
  Extract .locres via FModel →
  Dump all namespaces/keys with pylocres →
  Build real classification table from actual game data →
  Test newline rendering in-game →
  Investigate font asset structure

Stage 1: Extraction (User performs once via FModel)
  FModel install → AES key auto-load →
  Export en/ko .locres files + font assets

Stage 2: Generation (Python tool, automated)
  Read extracted .locres files →
  Classify text entries by type →
  Merge en+ko text per classification rules →
  Build merged .locres →
  Package font assets →
  Create mod .pak file →
  Install to ~mods/ folder
```

**Stage 0 outputs** are committed to the repository as:
- `config/default.yaml` — verified namespace→merge-rule mappings
- `docs/discovery_report.md` — full namespace/key inventory and test results

### System Diagram

```
[User's Game Directory]
  Arise/Content/Paks/
    pakchunk0-WindowsNoEditor.pak (AES encrypted, base game)
    ...
    ~mods/
      TalesOfArise_DualSub_P.pak  ← generated mod (unencrypted)

[Extracted via FModel] ──────────────────┐
  extracted/                             │
    en/Game.locres   (English strings)   │
    ko/Game.locres   (Korean strings)    ├──→ [dualsub CLI tool]
    fonts/           (Korean font .uasset)    │
                                              ▼
                                    merged/Game.locres
                                    + font assets
                                              │
                                              ▼
                                    ~mods/TalesOfArise_DualSub_P.pak
```

## Technical Details

### 1. .locres File Format

Tales of Arise uses UE4's standard `.locres` binary format:

- **Magic:** 16 bytes (`0E 14 74 75 67 4A 03 FC 4A 15 90 9D C3 37 7F 1B`)
- **Version:** Likely v2 (Optimized/CRC32) or v3 (CityHash64)
- **String encoding:** FString format
  - Positive length → ASCII (length bytes + null terminator)
  - Negative length → UTF-16-LE (|length| * 2 bytes + null terminator pair)
  - Zero → empty string
- **Structure:** Namespaces → Keys → String table index → Shared string LUT

Korean text will always use **UTF-16-LE** encoding (negative length prefix). When merging English (ASCII) + Korean (UTF-16-LE), the merged string must be stored as UTF-16-LE since it contains non-ASCII characters.

**Library:** `pylocres` (pip installable) for reading/writing .locres files.

### 2. Text Merge Strategy

#### Classification by Namespace/Key Pattern

**PROVISIONAL:** The patterns below are placeholders. Stage 0 (Discovery) will extract the actual namespace/key inventory from the game's .locres files and replace this table with verified patterns.

| Text Type | Pattern Examples (provisional) | Merge Rule |
|-----------|-------------------------------|------------|
| Story dialogue | TBD via discovery | `en\nko` (dual line) |
| Skit dialogue | TBD via discovery | `en\nko` (dual line) |
| Item names | TBD via discovery | `en / ko` (single line) |
| Item/skill descriptions | TBD via discovery | `en\n\nko` (dual with blank line) |
| UI labels/buttons | TBD via discovery | `en / ko` short, or `ko` if overflow |
| Tutorial/tips | TBD via discovery | `en\n\nko` (dual with blank line) |
| Battle text | TBD via discovery | `en / ko` short form |
| NPC/character names | TBD via discovery | `en / ko` (single line) |
| Location names | TBD via discovery | `en / ko` (single line) |
| Unclassified | * | `en\nko` (dual, default) |

**Discovery process:**
1. Export en .locres and ko .locres via FModel
2. Run `python -m dualsub discover --locres-dir ./extracted` to dump all namespaces/keys
3. Manually review and categorize each namespace pattern
4. Update `config/default.yaml` with verified patterns

#### Merge Rules

```python
def merge_dialogue(en: str, ko: str) -> str:
    """Merge with newline separator for dialogue."""
    if not en and not ko:
        return ""
    if not ko:
        return en  # No Korean translation available
    if not en:
        return ko  # No English source
    return f"{en}\n{ko}"

def merge_item_name(en: str, ko: str) -> str:
    """Merge with slash separator for short text."""
    if not ko:
        return en
    return f"{en} / {ko}"

def merge_korean_only(en: str, ko: str) -> str:
    """Use Korean only for space-constrained UI."""
    return ko if ko else en
```

#### Rich Text Tag Preservation

- If original text contains UE4 rich text tags (e.g., `<RichText.Bold>text</>`), tags are preserved on the English line
- Korean line is appended without tags (plain text) to avoid formatting conflicts
- If both languages have tags, both are preserved as-is

#### Edge Cases

- **Empty strings:** Kept empty (no merge)
- **English-only keys (no Korean match):** English preserved as-is
- **Korean-only keys (no English match):** Korean preserved as-is
- **Strings with existing `\n`:** Use `\n━━━\n` as visual separator between languages
- **Very long merged text:** No truncation (UE4 text widgets support scrolling/wrapping)

### 3. Font Handling

**Problem:** When running in English locale, the game may not load Korean font glyphs → tofu boxes (□□□).

UE4's composite font system uses **culture-specific sub-font families**. Korean fonts configured with a `ko` culture restriction will NOT activate when the game runs in English locale. Simply including the Korean font file is not enough.

**Investigation required (Stage 0):**
1. Use FModel to locate the game's composite font definition asset (e.g., `Arise/Content/UI/Font/*.uasset`)
2. Inspect the `UFont`/`UFontFace` asset to determine:
   - Whether Korean sub-fonts have culture restrictions (`Cultures: "ko"`)
   - What Unicode ranges are assigned to each sub-typeface
   - Whether a fallback typeface exists that covers CJK ranges
3. Based on findings, choose one of these approaches:

**Approach A (preferred):** Override the composite font definition asset to add Korean Unicode ranges (U+AC00-U+D7AF) to a culture-unrestricted sub-font entry. This requires modifying the .uasset font definition and including it in the mod PAK.

**Approach B:** Replace the English locale's primary font with one that natively includes Hangul coverage (e.g., a font like Noto Sans CJK that covers both Latin and Korean).

**Approach C:** If the game already uses a fallback typeface without culture restrictions that covers CJK, simply including the Korean font .uasset at the correct path may work.

**Font asset paths** (to be confirmed via FModel):
- Likely under `Arise/Content/UI/Font/` or similar

**This is the highest-risk item in the project.** If none of the approaches work without engine-level changes, the fallback is to require users to set their Steam language to Korean (which loads Korean fonts) while using our merged en-primary locres.

### 4. PAK File Generation

**Mod PAK requirements:**
- Filename: `TalesOfArise_DualSub_P.pak` (the `_P` suffix marks it as a patch PAK)
- Placed in: `Arise/Content/Paks/~mods/`
- **Unencrypted** (UE4 loads unencrypted mod PAKs alongside encrypted base PAKs)
- PAK version: v5 confirmed (PAK footer parsed from game files shows version 5)
- Mount point: `../../../`

**Contents of mod PAK:**
```
Arise/Content/Localization/Game/en/Game.locres  (merged dual-language)
Arise/Content/UI/Font/[Korean font assets]      (if needed)
```

**PAK building:** Use `repak` CLI tool (Rust, pre-built Windows binaries from GitHub releases). The tool will auto-download repak on first run if not found in PATH.

### 6. Validation Requirements (Stage 0)

Before the merge pipeline can be trusted, these must be validated empirically:

| Validation | Method | Pass Criteria |
|-----------|--------|---------------|
| **Newline rendering** | Create a test .locres with `"Line1\nLine2"`, package as mod PAK, launch game | Text displays as two lines, not literal `\n` |
| **CRLF vs LF** | If `\n` fails, retry with `\r\n` | One of them must render as line break |
| **pylocres round-trip** | Read game .locres → write back unmodified → load in game | Game loads without errors; strings display correctly |
| **Source string hash** | Modify a string, write with pylocres, check in-game | Modified string appears (hash is handled correctly) |
| **Mod PAK loading** | Place unencrypted `_P.pak` in `~mods/` | Game loads mod content, overriding base strings |
| **Font rendering** | Include Korean font override, display Korean text in English locale | Korean characters render correctly (no tofu) |

If `\n` does NOT work in .locres strings, fallback strategies:
1. Try `\r\n` (CRLF)
2. Try UE4 rich text `<br>` tag (if subtitle widget uses `URichTextBlock`)
3. Use single-line merge only: `en / ko` format for all text types

### 7. Error Handling

| Scenario | Behavior |
|----------|----------|
| Mismatched .locres versions (en/ko from different game updates) | Warn user, proceed with key intersection only |
| Corrupted/truncated .locres file | Abort with clear error message |
| Game directory not found | Abort with path suggestion |
| repak not found | Auto-download from GitHub releases, or abort with install instructions |
| Key exists in en but not ko | Keep English only (no merge) |
| Key exists in ko but not en | Keep Korean only |
| pylocres write failure | Abort with error, preserve original files |

### 5. Configuration

```yaml
# config/default.yaml

# Primary language (displayed first)
primary_language: en

# Secondary language (displayed below primary)
secondary_language: ko

# Separator between languages in dialogue
dialogue_separator: "\n"

# Separator for item names (single-line merge)
item_name_separator: " / "

# Separator when original text already contains newlines
multiline_separator: "\n━━━\n"

# Classification overrides
# Users can force specific namespaces to use specific merge rules
overrides:
  # "namespace_pattern": "merge_rule"
  # Example: "ST_MyCustom_*": "dual"
```

## Project Structure

```
tales-of-arise-dualsub/
├── README.md                       # Install guide (Korean + English)
├── LICENSE                         # MIT
├── pyproject.toml                  # Python project config
├── requirements.txt                # Dependencies
├── dualsub/
│   ├── __init__.py
│   ├── cli.py                      # CLI entry point (argparse)
│   ├── locres_parser.py            # .locres read/write via pylocres
│   ├── merger.py                   # en/ko text merge logic
│   ├── classifier.py               # Text type classification by namespace/key
│   ├── pak_builder.py              # Mod .pak generation (repak wrapper or native)
│   ├── font_handler.py             # Font asset copy/validation
│   ├── installer.py                # Copy mod .pak to game ~mods/ folder
│   └── config.py                   # YAML config management
├── config/
│   └── default.yaml                # Default classification rules
├── docs/
│   ├── fmodel_guide.md             # FModel extraction guide with screenshots
│   └── superpowers/specs/          # Design specs
├── tests/
│   ├── test_merger.py              # Merge logic unit tests
│   ├── test_classifier.py          # Classification tests
│   └── test_locres_parser.py       # Parser tests
└── .gitignore
```

## CLI Interface

```bash
# Basic usage
python -m dualsub generate \
  --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise" \
  --locres-dir "./extracted" \
  --primary en \
  --secondary ko

# With custom config
python -m dualsub generate \
  --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise" \
  --locres-dir "./extracted" \
  --config ./my_config.yaml

# Install mod (copy .pak to ~mods/)
python -m dualsub install \
  --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise" \
  --pak ./output/TalesOfArise_DualSub_P.pak

# Preview merge results (dry run)
python -m dualsub preview \
  --locres-dir "./extracted" \
  --primary en \
  --secondary ko \
  --limit 20

# Discover namespaces/keys (Stage 0)
python -m dualsub discover \
  --locres-dir "./extracted" \
  --output ./discovery_report.json

# Uninstall mod (remove .pak from ~mods/)
python -m dualsub uninstall \
  --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise"
```

## Risk Mitigation

| Risk | Mitigation |
|------|-----------|
| Korean font not loading | Include font assets in mod PAK; test with FModel path verification |
| Text overflow in UI | Classify UI elements as Korean-only; configurable per-namespace |
| Game update breaks mod | Tool re-generates from updated game files; no hardcoded offsets |
| .locres format mismatch | pylocres supports all locres versions (Legacy through CityHash) |
| Namespace patterns unknown | First run does a scan and reports all namespaces for user review |
| PAK loading order wrong | Use `_P.pak` suffix and `~mods/` folder for guaranteed override |

## Success Criteria

1. All story dialogue displays both English and Korean text without garbled characters
2. Korean text renders with correct font (no tofu boxes)
3. UI elements display Korean (or dual where space permits) without layout breakage
4. Tool runs on Windows with Python 3.10+ and produces a working mod .pak
5. No copyrighted game data is included in the repository
6. Clear README with step-by-step instructions for non-technical users
7. `dualsub uninstall` command removes the mod PAK cleanly
