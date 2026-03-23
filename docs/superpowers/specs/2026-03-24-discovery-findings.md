# Tales of Arise Dual Subtitle Mod — Stage 0 Discovery Findings

**Date:** 2026-03-24

## AES Key

```
0x61FC71A1376A29598393E2BFB976B275705F460E29399CFD1F9C060C8CD6CE40
```

Source: CS.RIN.RU AES key collection. Verified: decrypts PAK index correctly (mount point `../../../`, 335,080 entries).

## File Structure

### 1. Engine Localization (Standard .locres)

Path: `Engine/Content/Localization/Engine/<lang>/Engine.locres`

Languages: en, es, ja, ko, pt-BR, zh-CN

- Standard UE4 .locres format, parseable with `pylocres`
- Contains engine/system strings (6,231 entries in English)
- **NOT game dialogue** — only engine UI strings

### 2. Game Text (UAsset DataTables) — Primary Target

Path: `Arise/Content/Localize/Text/<lang-code>/Release/Arise/String/`

Languages: de-DE, en-US, es, es-MX, fr-FR, it-IT, ja-JP, **ko-KR**, pt-BR, ru-RU, zh-CN, zh-TW

Structure per language:
```
Arise/Content/Localize/Text/en-US/Release/Arise/String/
  Battle/       — Btl_Arts, Btl_Rank, Btl_Unit, Btl_Voice, STR_BATTLE, etc.
  BW/           — STR_BW_TITLE, STR_BW_UPLOAD
  Game/         — item databases, quest guides, recipes, etc.
  MessageData/  — dialogue/event messages (MSG_MEP_*, STR_EVENT_*)
  System/       — system strings
```

- **.uasset/.uexp format** (NOT .locres)
- ~3,250 files per language (1,625 .uasset + 1,625 .uexp pairs)
- Each .uasset is a UE4 DataTable containing text entries
- Game loads the appropriate language folder based on Steam language setting

### 3. Language-Independent Message Data

Path: `Arise/Content/Release/Arise/String/MessageData/`

- Contains dialogue scripts: `MSG_MEP_010_*`, `MSG_MEP_040_*`, etc.
- These are the BASE message files (language-neutral structure)
- The localized text overrides come from `Localize/Text/<lang>/` folder

### 4. Platform-Specific Text

Path: `Arise/Content/Localize/Text/<lang>/Platforms/ForSteam/String/`

- Steam-specific strings (DLC names, system messages)
- Small subset (~20 files per language)

## Key Insights

1. **The game does NOT use .locres for dialogue** — uses .uasset DataTables instead
2. **Each language has its own complete copy** of all text files under `Localize/Text/<lang-code>/`
3. **The en-US and ko-KR folders have matching file structures** — same filenames, same hierarchy
4. **To create dual subtitles:** merge matching .uasset files from en-US and ko-KR, placing combined text in each DataTable entry
5. **Mod deployment:** create a mod PAK with modified .uasset files at the en-US path (overrides base game English text with dual text)

## Tool Requirements (Updated)

The existing `dualsub` Python tool was built for .locres files. It needs to be extended:

1. **UAsset parsing** — need to read/write .uasset/.uexp DataTable files
   - Option A: Use `UAssetAPI` (C#/.NET) — most mature, full UE4 asset support
   - Option B: Use `unreal_pak` or similar Python library
   - Option C: Binary patch .uexp files directly (risky, fragile)

2. **File extraction** — `repak` with AES key works perfectly for this

3. **Mod PAK creation** — `repak pack` to create the mod PAK with merged files

## Extraction Commands (Verified)

```powershell
$repak = 'C:\Users\noel\Downloads\repak\repak.exe'
$key = '0x61FC71A1376A29598393E2BFB976B275705F460E29399CFD1F9C060C8CD6CE40'
$pak = 'D:\SteamLibrary\steamapps\common\Tales of Arise\Arise\Content\Paks\pakchunk0-WindowsNoEditor.pak'

# Extract English text files
& $repak -a $key unpack -f -o extracted -i 'Arise/Content/Localize/Text/en-US' $pak

# Extract Korean text files
& $repak -a $key unpack -f -o extracted -i 'Arise/Content/Localize/Text/ko-KR' $pak
```

## Next Steps

1. Extract sample en-US and ko-KR .uasset files
2. Analyze .uasset DataTable structure (determine text field layout)
3. Build or integrate a .uasset parser (Python or C#)
4. Implement text merging at the .uasset level
5. Create mod PAK with merged files
6. Test in-game
