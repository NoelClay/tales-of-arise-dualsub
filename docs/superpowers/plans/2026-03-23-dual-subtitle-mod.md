# Tales of Arise Dual Subtitle Mod — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python CLI tool that merges English and Korean `.locres` files from Tales of Arise into a dual-subtitle mod `.pak` file.

**Architecture:** Two-stage workflow — users extract `.locres` files via FModel (one-time), then our CLI reads both locres, classifies text by namespace, merges per classification rules, and packages the result into an unencrypted mod `.pak` via `repak`. A discovery command dumps namespace/key inventories for building the classification table.

**Tech Stack:** Python 3.10+, `pylocres` (locres read/write), `repak` CLI (PAK packaging), `PyYAML` (config), `pytest` (testing)

**Spec:** `docs/superpowers/specs/2026-03-23-dual-subtitle-mod-design.md`

**Project root:** `C:/Users/noel/Documents/GitHub/tales-of-arise-dualsub`

---

## File Map

| File | Responsibility |
|------|---------------|
| `dualsub/__init__.py` | Package marker, version string |
| `dualsub/__main__.py` | `python -m dualsub` entry point |
| `dualsub/cli.py` | Argparse CLI with subcommands: `generate`, `discover`, `preview`, `install`, `uninstall` |
| `dualsub/locres_io.py` | Read/write `.locres` files via `pylocres`, return dict of `{(namespace, key): text}` |
| `dualsub/merger.py` | Merge two language dicts into one using classification rules |
| `dualsub/classifier.py` | Map `(namespace, key)` → merge rule using fnmatch patterns from config |
| `dualsub/pak_builder.py` | Prepare file tree + invoke `repak pack` to create `.pak` |
| `dualsub/installer.py` | Copy/remove `.pak` to/from game `~mods/` folder |
| `dualsub/config.py` | Load/validate YAML config with defaults |
| `config/default.yaml` | Default merge rules (provisional, updated after Stage 0 discovery) |
| `pyproject.toml` | Project metadata, dependencies, entry point |
| `tests/test_merger.py` | Merger unit tests |
| `tests/test_classifier.py` | Classifier unit tests |
| `tests/test_locres_io.py` | Locres I/O round-trip tests |
| `tests/test_cli.py` | CLI integration tests |
| `tests/conftest.py` | Shared fixtures (sample locres data, temp dirs) |

---

## Task 1: Project Scaffolding

**Files:**
- Create: `pyproject.toml`, `requirements.txt`, `.gitignore`, `dualsub/__init__.py`, `dualsub/__main__.py`, `config/default.yaml`, `tests/conftest.py`

- [ ] **Step 1: Create `pyproject.toml`**

```toml
[build-system]
requires = ["setuptools>=68.0"]
build-backend = "setuptools.build_meta"

[project]
name = "tales-of-arise-dualsub"
version = "0.1.0"
description = "Dual subtitle (EN/KO) mod generator for Tales of Arise"
requires-python = ">=3.10"
license = {text = "MIT"}
dependencies = [
    "pylocres>=0.1.9",
    "pyyaml>=6.0",
]

[project.optional-dependencies]
dev = ["pytest>=7.0"]

[project.scripts]
dualsub = "dualsub.cli:main"
```

- [ ] **Step 2: Create `requirements.txt`**

```
pylocres>=0.1.9
pyyaml>=6.0
pytest>=7.0
```

- [ ] **Step 3: Create `.gitignore`**

```
__pycache__/
*.pyc
*.egg-info/
dist/
build/
.venv/
output/
extracted/
*.pak
```

- [ ] **Step 4: Create `dualsub/__init__.py`**

```python
__version__ = "0.1.0"
```

- [ ] **Step 5: Create `dualsub/__main__.py`**

```python
from dualsub.cli import main

if __name__ == "__main__":
    main()
```

- [ ] **Step 6: Create `config/default.yaml`**

```yaml
primary_language: en
secondary_language: ko

# Merge rules: "dual_line", "single_line", "secondary_only"
# "dual_line"      → "English text\nKorean text"
# "single_line"    → "English text / Korean text"
# "secondary_only" → "Korean text"
default_rule: dual_line

dialogue_separator: "\n"
item_separator: " / "
multiline_separator: "\n━━━\n"

# namespace_pattern → merge_rule
# PROVISIONAL: update after Stage 0 discovery with real namespace patterns
rules: {}
```

- [ ] **Step 7: Create `tests/conftest.py`**

```python
import pytest
from pathlib import Path


@pytest.fixture
def tmp_output(tmp_path):
    """Temporary output directory."""
    out = tmp_path / "output"
    out.mkdir()
    return out


@pytest.fixture
def sample_en_strings():
    """Sample English localization entries."""
    return {
        ("ST_Dialog", "DLG_001"): "Hello, my name is Alphen.",
        ("ST_Dialog", "DLG_002"): "I don't remember anything.",
        ("ST_Item", "ITEM_001"): "Apple Gel",
        ("ST_Item", "ITEM_DESC_001"): "Restores a small amount of HP.",
        ("ST_UI", "BTN_OK"): "OK",
        ("ST_UI", "BTN_CANCEL"): "Cancel",
        ("ST_Dialog", "DLG_003"): "",
        ("ST_Dialog", "DLG_MULTILINE"): "Line one.\nLine two.",
    }


@pytest.fixture
def sample_ko_strings():
    """Sample Korean localization entries."""
    return {
        ("ST_Dialog", "DLG_001"): "안녕, 내 이름은 알펜이야.",
        ("ST_Dialog", "DLG_002"): "아무것도 기억나지 않아.",
        ("ST_Item", "ITEM_001"): "애플 그미",
        ("ST_Item", "ITEM_DESC_001"): "HP를 소량 회복한다.",
        ("ST_UI", "BTN_OK"): "확인",
        ("ST_UI", "BTN_CANCEL"): "취소",
        ("ST_Dialog", "DLG_003"): "",
        ("ST_Battle", "SKL_001"): "마신검",
    }
```

- [ ] **Step 8: Install dependencies and verify**

Run: `cd C:/Users/noel/Documents/GitHub/tales-of-arise-dualsub && py -m pip install pylocres pyyaml pytest`
Expected: all install successfully

- [ ] **Step 9: Commit**

```bash
git add -A
git commit -m "chore: scaffold project with pyproject.toml, config, and test fixtures"
```

---

## Task 2: Config Module

**Files:**
- Create: `dualsub/config.py`
- Test: `tests/test_config.py`

- [ ] **Step 1: Write test**

```python
# tests/test_config.py
from dualsub.config import load_config


def test_load_default_config():
    cfg = load_config()
    assert cfg.primary_language == "en"
    assert cfg.secondary_language == "ko"
    assert cfg.default_rule == "dual_line"
    assert cfg.dialogue_separator == "\n"
    assert cfg.item_separator == " / "
    assert isinstance(cfg.rules, dict)


def test_load_custom_config(tmp_path):
    custom = tmp_path / "custom.yaml"
    custom.write_text(
        'primary_language: ja\n'
        'secondary_language: en\n'
        'default_rule: single_line\n'
        'dialogue_separator: "\\n"\n'
        'item_separator: " | "\n'
        'multiline_separator: "\\n---\\n"\n'
        'rules:\n'
        '  "NS_Dialog_*": dual_line\n'
    )
    cfg = load_config(str(custom))
    assert cfg.primary_language == "ja"
    assert cfg.secondary_language == "en"
    assert cfg.default_rule == "single_line"
    assert cfg.rules == {"NS_Dialog_*": "dual_line"}


def test_config_invalid_rule(tmp_path):
    custom = tmp_path / "bad.yaml"
    custom.write_text(
        'primary_language: en\n'
        'secondary_language: ko\n'
        'default_rule: invalid_rule\n'
        'dialogue_separator: "\\n"\n'
        'item_separator: " / "\n'
        'multiline_separator: "\\n"\n'
        'rules: {}\n'
    )
    import pytest
    with pytest.raises(ValueError, match="invalid_rule"):
        load_config(str(custom))
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd C:/Users/noel/Documents/GitHub/tales-of-arise-dualsub && py -m pytest tests/test_config.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'dualsub.config'`

- [ ] **Step 3: Implement `dualsub/config.py`**

```python
from dataclasses import dataclass, field
from pathlib import Path
import yaml

VALID_RULES = {"dual_line", "single_line", "secondary_only"}
_DEFAULT_CONFIG = Path(__file__).resolve().parent.parent / "config" / "default.yaml"


@dataclass
class Config:
    primary_language: str = "en"
    secondary_language: str = "ko"
    default_rule: str = "dual_line"
    dialogue_separator: str = "\n"
    item_separator: str = " / "
    multiline_separator: str = "\n━━━\n"
    rules: dict[str, str] = field(default_factory=dict)


def load_config(path: str | None = None) -> Config:
    config_path = Path(path) if path else _DEFAULT_CONFIG
    if config_path.exists():
        with open(config_path, encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    else:
        data = {}

    cfg = Config(
        primary_language=data.get("primary_language", "en"),
        secondary_language=data.get("secondary_language", "ko"),
        default_rule=data.get("default_rule", "dual_line"),
        dialogue_separator=data.get("dialogue_separator", "\n"),
        item_separator=data.get("item_separator", " / "),
        multiline_separator=data.get("multiline_separator", "\n━━━\n"),
        rules=data.get("rules") or {},
    )

    if cfg.default_rule not in VALID_RULES:
        raise ValueError(
            f"Invalid default_rule: '{cfg.default_rule}'. Must be one of {VALID_RULES}"
        )
    for pattern, rule in cfg.rules.items():
        if rule not in VALID_RULES:
            raise ValueError(
                f"Invalid rule '{rule}' for pattern '{pattern}'. Must be one of {VALID_RULES}"
            )

    return cfg
```

- [ ] **Step 4: Run tests**

Run: `py -m pytest tests/test_config.py -v`
Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add dualsub/config.py tests/test_config.py
git commit -m "feat: add config module with YAML loading and validation"
```

---

## Task 3: Classifier Module

**Files:**
- Create: `dualsub/classifier.py`
- Test: `tests/test_classifier.py`

- [ ] **Step 1: Write test**

```python
# tests/test_classifier.py
from dualsub.classifier import Classifier


def test_default_rule():
    c = Classifier(rules={}, default_rule="dual_line")
    assert c.classify("AnyNamespace", "AnyKey") == "dual_line"


def test_matching_namespace():
    c = Classifier(
        rules={"ST_Dialog_*": "dual_line", "ST_UI_*": "secondary_only"},
        default_rule="single_line",
    )
    assert c.classify("ST_Dialog_Main", "key1") == "dual_line"
    assert c.classify("ST_UI_Menu", "key2") == "secondary_only"
    assert c.classify("ST_Battle", "key3") == "single_line"


def test_first_match_wins():
    c = Classifier(
        rules={"ST_*": "dual_line", "ST_UI_*": "secondary_only"},
        default_rule="single_line",
    )
    # ST_UI_Menu matches ST_* first
    assert c.classify("ST_UI_Menu", "key") == "dual_line"


def test_empty_rules():
    c = Classifier(rules={}, default_rule="secondary_only")
    assert c.classify("Anything", "key") == "secondary_only"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `py -m pytest tests/test_classifier.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `dualsub/classifier.py`**

```python
from fnmatch import fnmatch


class Classifier:
    def __init__(self, rules: dict[str, str], default_rule: str):
        self._rules = list(rules.items())
        self._default = default_rule

    def classify(self, namespace: str, key: str) -> str:
        for pattern, rule in self._rules:
            if fnmatch(namespace, pattern):
                return rule
        return self._default
```

- [ ] **Step 4: Run tests**

Run: `py -m pytest tests/test_classifier.py -v`
Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
git add dualsub/classifier.py tests/test_classifier.py
git commit -m "feat: add classifier module for namespace-based merge rule matching"
```

---

## Task 4: Merger Module

**Files:**
- Create: `dualsub/merger.py`
- Test: `tests/test_merger.py`

- [ ] **Step 1: Write test**

```python
# tests/test_merger.py
from dualsub.merger import merge_texts
from dualsub.classifier import Classifier


def test_dual_line_merge(sample_en_strings, sample_ko_strings):
    classifier = Classifier(rules={}, default_rule="dual_line")
    result = merge_texts(sample_en_strings, sample_ko_strings, classifier, sep="\n")
    # Dialogue should be merged with newline
    assert result[("ST_Dialog", "DLG_001")] == (
        "Hello, my name is Alphen.\n안녕, 내 이름은 알펜이야."
    )


def test_single_line_merge(sample_en_strings, sample_ko_strings):
    classifier = Classifier(
        rules={"ST_Item": "single_line"},
        default_rule="dual_line",
    )
    result = merge_texts(
        sample_en_strings, sample_ko_strings, classifier,
        sep="\n", item_sep=" / ",
    )
    assert result[("ST_Item", "ITEM_001")] == "Apple Gel / 애플 그미"


def test_secondary_only(sample_en_strings, sample_ko_strings):
    classifier = Classifier(
        rules={"ST_UI*": "secondary_only"},
        default_rule="dual_line",
    )
    result = merge_texts(sample_en_strings, sample_ko_strings, classifier, sep="\n")
    assert result[("ST_UI", "BTN_OK")] == "확인"
    assert result[("ST_UI", "BTN_CANCEL")] == "취소"


def test_empty_strings_stay_empty(sample_en_strings, sample_ko_strings):
    classifier = Classifier(rules={}, default_rule="dual_line")
    result = merge_texts(sample_en_strings, sample_ko_strings, classifier, sep="\n")
    assert result[("ST_Dialog", "DLG_003")] == ""


def test_en_only_key_preserved(sample_en_strings, sample_ko_strings):
    classifier = Classifier(rules={}, default_rule="dual_line")
    result = merge_texts(sample_en_strings, sample_ko_strings, classifier, sep="\n")
    # DLG_MULTILINE exists in en only
    assert result[("ST_Dialog", "DLG_MULTILINE")] == "Line one.\nLine two."


def test_ko_only_key_preserved(sample_en_strings, sample_ko_strings):
    classifier = Classifier(rules={}, default_rule="dual_line")
    result = merge_texts(sample_en_strings, sample_ko_strings, classifier, sep="\n")
    # SKL_001 exists in ko only
    assert result[("ST_Battle", "SKL_001")] == "마신검"


def test_multiline_source_uses_visual_separator(sample_en_strings, sample_ko_strings):
    # DLG_MULTILINE has \n in source — if ko existed, should use multiline_sep
    en = {("NS", "K"): "Line1\nLine2"}
    ko = {("NS", "K"): "줄1\n줄2"}
    classifier = Classifier(rules={}, default_rule="dual_line")
    result = merge_texts(en, ko, classifier, sep="\n", multiline_sep="\n━━━\n")
    assert result[("NS", "K")] == "Line1\nLine2\n━━━\n줄1\n줄2"


def test_secondary_only_falls_back_to_primary():
    en = {("NS", "K"): "English"}
    ko = {}
    classifier = Classifier(rules={"NS": "secondary_only"}, default_rule="dual_line")
    result = merge_texts(en, ko, classifier, sep="\n")
    assert result[("NS", "K")] == "English"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `py -m pytest tests/test_merger.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `dualsub/merger.py`**

```python
from dualsub.classifier import Classifier

StringDict = dict[tuple[str, str], str]


def merge_texts(
    primary: StringDict,
    secondary: StringDict,
    classifier: Classifier,
    sep: str = "\n",
    item_sep: str = " / ",
    multiline_sep: str = "\n━━━\n",
) -> StringDict:
    all_keys = sorted(set(primary.keys()) | set(secondary.keys()))
    result: StringDict = {}

    for key in all_keys:
        namespace, entry_key = key
        en = primary.get(key, "")
        ko = secondary.get(key, "")
        rule = classifier.classify(namespace, entry_key)
        result[key] = _apply_rule(rule, en, ko, sep, item_sep, multiline_sep)

    return result


def _apply_rule(
    rule: str, en: str, ko: str,
    sep: str, item_sep: str, multiline_sep: str,
) -> str:
    if not en and not ko:
        return ""

    if rule == "secondary_only":
        return ko if ko else en

    if not ko:
        return en
    if not en:
        return ko

    if rule == "single_line":
        return f"{en}{item_sep}{ko}"

    # dual_line
    if "\n" in en or "\n" in ko:
        return f"{en}{multiline_sep}{ko}"
    return f"{en}{sep}{ko}"
```

- [ ] **Step 4: Run tests**

Run: `py -m pytest tests/test_merger.py -v`
Expected: 8 passed

- [ ] **Step 5: Commit**

```bash
git add dualsub/merger.py tests/test_merger.py
git commit -m "feat: add merger module with dual_line, single_line, and secondary_only rules"
```

---

## Task 5: Locres I/O Module

**Files:**
- Create: `dualsub/locres_io.py`
- Test: `tests/test_locres_io.py`

- [ ] **Step 1: Write test**

```python
# tests/test_locres_io.py
from dualsub.locres_io import read_locres, write_locres


def test_round_trip(tmp_path):
    """Write a locres, read it back, verify contents match."""
    original = {
        ("TestNS", "key_ascii"): "Hello world",
        ("TestNS", "key_korean"): "안녕하세요",
        ("OtherNS", "key_mixed"): "Hello 안녕",
        ("TestNS", "key_empty"): "",
    }
    out_file = tmp_path / "test.locres"
    write_locres(original, str(out_file))

    loaded, hashes = read_locres(str(out_file))
    # Empty strings may or may not round-trip — filter them
    original_nonempty = {k: v for k, v in original.items() if v}
    loaded_nonempty = {k: v for k, v in loaded.items() if v}
    assert loaded_nonempty == original_nonempty
    # Hashes should exist for all non-empty entries
    assert len(hashes) == len(loaded_nonempty)


def test_round_trip_preserves_hashes(tmp_path):
    """Write with explicit hashes, read back, verify hashes preserved."""
    data = {("NS", "K"): "Hello"}
    custom_hashes = {("NS", "K"): 99999}
    out_file = tmp_path / "test.locres"
    write_locres(data, str(out_file), hashes=custom_hashes)

    loaded, loaded_hashes = read_locres(str(out_file))
    assert loaded_hashes[("NS", "K")] == 99999


def test_read_nonexistent_file():
    import pytest
    with pytest.raises(FileNotFoundError):
        read_locres("/nonexistent/path.locres")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `py -m pytest tests/test_locres_io.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `dualsub/locres_io.py`**

```python
from pathlib import Path
from pylocres import LocresFile, Namespace, Entry, LocresVersion, entry_hash

# Key = (namespace, key), Value = (text, source_hash)
LocresKey = tuple[str, str]
StringDict = dict[LocresKey, str]
HashDict = dict[LocresKey, int]


def read_locres(path: str) -> tuple[StringDict, HashDict]:
    """Read a .locres file. Returns (strings_dict, hashes_dict)."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Locres file not found: {path}")

    locres = LocresFile()
    locres.read(str(p))

    strings: StringDict = {}
    hashes: HashDict = {}
    for ns in locres:
        for entry in ns:
            key = (ns.name, entry.key)
            strings[key] = entry.translation
            hashes[key] = entry.hash
    return strings, hashes


def write_locres(
    data: StringDict,
    path: str,
    hashes: HashDict | None = None,
) -> None:
    """Write a .locres file. Uses original source hashes if provided."""
    locres = LocresFile()
    locres.version = LocresVersion.Optimized

    namespaces: dict[str, Namespace] = {}
    for (ns_name, key), text in data.items():
        if not text:
            continue
        if ns_name not in namespaces:
            ns = Namespace(ns_name)
            namespaces[ns_name] = ns
            locres.add(ns)
        # Preserve original source hash if available, else compute from text
        h = hashes.get((ns_name, key), entry_hash(text)) if hashes else entry_hash(text)
        entry = Entry(key=key, translation=text, value=h, is_hash=True)
        namespaces[ns_name].add(entry)

    locres.write(str(path))
```

- [ ] **Step 4: Run tests**

Run: `py -m pytest tests/test_locres_io.py -v`
Expected: 2 passed

- [ ] **Step 5: Commit**

```bash
git add dualsub/locres_io.py tests/test_locres_io.py
git commit -m "feat: add locres I/O module wrapping pylocres for read/write"
```

---

## Task 6: PAK Builder Module

**Files:**
- Create: `dualsub/pak_builder.py`
- Test: `tests/test_pak_builder.py`

- [ ] **Step 1: Write test**

```python
# tests/test_pak_builder.py
import subprocess
from unittest.mock import patch, MagicMock
from pathlib import Path
from dualsub.pak_builder import prepare_pak_tree, build_pak, find_repak


def test_prepare_pak_tree(tmp_path):
    locres_file = tmp_path / "merged.locres"
    locres_file.write_bytes(b"fake locres data")

    tree_dir = tmp_path / "pak_tree"
    prepare_pak_tree(
        locres_path=str(locres_file),
        output_dir=str(tree_dir),
        locres_pak_path="Arise/Content/Localization/Game/en/Game.locres",
        font_files=[],
    )

    expected = tree_dir / "Arise" / "Content" / "Localization" / "Game" / "en" / "Game.locres"
    assert expected.exists()
    assert expected.read_bytes() == b"fake locres data"


def test_prepare_pak_tree_with_fonts(tmp_path):
    locres_file = tmp_path / "merged.locres"
    locres_file.write_bytes(b"locres")

    font_src = tmp_path / "font.uasset"
    font_src.write_bytes(b"font data")

    tree_dir = tmp_path / "pak_tree"
    prepare_pak_tree(
        locres_path=str(locres_file),
        output_dir=str(tree_dir),
        locres_pak_path="Arise/Content/Localization/Game/en/Game.locres",
        font_files=[
            (str(font_src), "Arise/Content/UI/Font/KoreanFont.uasset"),
        ],
    )

    font_dest = tree_dir / "Arise" / "Content" / "UI" / "Font" / "KoreanFont.uasset"
    assert font_dest.exists()


def test_find_repak_not_found():
    with patch("shutil.which", return_value=None):
        result = find_repak()
        assert result is None
```

- [ ] **Step 2: Run test to verify it fails**

Run: `py -m pytest tests/test_pak_builder.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `dualsub/pak_builder.py`**

```python
import shutil
import subprocess
from pathlib import Path


def find_repak() -> str | None:
    return shutil.which("repak")


def prepare_pak_tree(
    locres_path: str,
    output_dir: str,
    locres_pak_path: str,
    font_files: list[tuple[str, str]],
) -> None:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    # Copy locres to correct path within tree
    dest = out / locres_pak_path
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(locres_path, dest)

    # Copy font files
    for src_path, pak_path in font_files:
        font_dest = out / pak_path
        font_dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_path, font_dest)


def build_pak(
    tree_dir: str,
    output_pak: str,
    repak_path: str | None = None,
    version: str = "V11",
) -> None:
    repak = repak_path or find_repak()
    if not repak:
        raise FileNotFoundError(
            "repak not found. Install from https://github.com/trumank/repak/releases "
            "and ensure it is on your PATH."
        )

    # NOTE: Default V11 covers UE 4.26+. Confirm actual version during Stage 0.
    # Override via pak_version parameter if needed.
    cmd = [repak, "pack", "--version", version, str(tree_dir), str(output_pak)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"repak failed:\n{result.stderr}")
```

- [ ] **Step 4: Run tests**

Run: `py -m pytest tests/test_pak_builder.py -v`
Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add dualsub/pak_builder.py tests/test_pak_builder.py
git commit -m "feat: add pak_builder module for preparing file tree and invoking repak"
```

---

## Task 7: Installer Module

**Files:**
- Create: `dualsub/installer.py`
- Test: `tests/test_installer.py`

- [ ] **Step 1: Write test**

```python
# tests/test_installer.py
from pathlib import Path
from dualsub.installer import install_pak, uninstall_pak, MOD_FILENAME

def test_install_creates_mods_dir(tmp_path):
    game_dir = tmp_path / "game" / "Arise" / "Content" / "Paks"
    game_dir.mkdir(parents=True)
    pak = tmp_path / "mod.pak"
    pak.write_bytes(b"pak data")

    install_pak(str(pak), str(tmp_path / "game"))
    installed = game_dir / "~mods" / MOD_FILENAME
    assert installed.exists()
    assert installed.read_bytes() == b"pak data"


def test_uninstall_removes_pak(tmp_path):
    game_dir = tmp_path / "game" / "Arise" / "Content" / "Paks" / "~mods"
    game_dir.mkdir(parents=True)
    pak = game_dir / MOD_FILENAME
    pak.write_bytes(b"pak data")

    removed = uninstall_pak(str(tmp_path / "game"))
    assert removed is True
    assert not pak.exists()


def test_uninstall_when_no_mod(tmp_path):
    game_dir = tmp_path / "game" / "Arise" / "Content" / "Paks"
    game_dir.mkdir(parents=True)

    removed = uninstall_pak(str(tmp_path / "game"))
    assert removed is False
```

- [ ] **Step 2: Run test to verify it fails**

Run: `py -m pytest tests/test_installer.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `dualsub/installer.py`**

```python
import shutil
from pathlib import Path

MOD_FILENAME = "TalesOfArise_DualSub_P.pak"


def _mods_dir(game_dir: str) -> Path:
    return Path(game_dir) / "Arise" / "Content" / "Paks" / "~mods"


def install_pak(pak_path: str, game_dir: str) -> Path:
    mods = _mods_dir(game_dir)
    mods.mkdir(parents=True, exist_ok=True)
    dest = mods / MOD_FILENAME
    shutil.copy2(pak_path, dest)
    return dest


def uninstall_pak(game_dir: str) -> bool:
    pak = _mods_dir(game_dir) / MOD_FILENAME
    if pak.exists():
        pak.unlink()
        return True
    return False
```

- [ ] **Step 4: Run tests**

Run: `py -m pytest tests/test_installer.py -v`
Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add dualsub/installer.py tests/test_installer.py
git commit -m "feat: add installer module for mod PAK install/uninstall"
```

---

## Task 8: CLI Module

**Files:**
- Create: `dualsub/cli.py`
- Test: `tests/test_cli.py`

- [ ] **Step 1: Write test**

```python
# tests/test_cli.py
import subprocess
import sys


def test_cli_help():
    result = subprocess.run(
        [sys.executable, "-m", "dualsub", "--help"],
        capture_output=True, text=True,
        cwd="C:/Users/noel/Documents/GitHub/tales-of-arise-dualsub",
    )
    assert result.returncode == 0
    assert "generate" in result.stdout
    assert "discover" in result.stdout
    assert "preview" in result.stdout
    assert "install" in result.stdout
    assert "uninstall" in result.stdout


def test_cli_discover_missing_dir():
    result = subprocess.run(
        [sys.executable, "-m", "dualsub", "discover", "--locres-dir", "/nonexistent"],
        capture_output=True, text=True,
        cwd="C:/Users/noel/Documents/GitHub/tales-of-arise-dualsub",
    )
    assert result.returncode != 0


def test_cli_preview(tmp_path):
    """Preview with synthetic locres files."""
    from dualsub.locres_io import write_locres

    en_dir = tmp_path / "en"
    en_dir.mkdir()
    ko_dir = tmp_path / "ko"
    ko_dir.mkdir()

    write_locres(
        {("NS", "K1"): "Hello", ("NS", "K2"): "World"},
        str(en_dir / "Game.locres"),
    )
    write_locres(
        {("NS", "K1"): "안녕", ("NS", "K2"): "세계"},
        str(ko_dir / "Game.locres"),
    )

    result = subprocess.run(
        [
            sys.executable, "-m", "dualsub", "preview",
            "--locres-dir", str(tmp_path),
            "--primary", "en",
            "--secondary", "ko",
            "--limit", "5",
        ],
        capture_output=True, text=True,
        cwd="C:/Users/noel/Documents/GitHub/tales-of-arise-dualsub",
    )
    assert result.returncode == 0
    assert "Hello" in result.stdout
    assert "안녕" in result.stdout
```

- [ ] **Step 2: Run test to verify it fails**

Run: `py -m pytest tests/test_cli.py -v`
Expected: FAIL

- [ ] **Step 3: Implement `dualsub/cli.py`**

```python
import argparse
import json
import sys
from pathlib import Path

from dualsub.config import load_config
from dualsub.locres_io import read_locres, write_locres
from dualsub.classifier import Classifier
from dualsub.merger import merge_texts
from dualsub.pak_builder import prepare_pak_tree, build_pak, find_repak
from dualsub.installer import install_pak, uninstall_pak, MOD_FILENAME


def cmd_generate(args):
    cfg = load_config(args.config)
    primary_lang = args.primary or cfg.primary_language
    secondary_lang = args.secondary or cfg.secondary_language
    locres_dir = Path(args.locres_dir)

    primary_file = locres_dir / primary_lang / "Game.locres"
    secondary_file = locres_dir / secondary_lang / "Game.locres"

    if not primary_file.exists():
        sys.exit(f"Primary locres not found: {primary_file}")
    if not secondary_file.exists():
        sys.exit(f"Secondary locres not found: {secondary_file}")

    print(f"Reading {primary_lang} locres...")
    primary, primary_hashes = read_locres(str(primary_file))
    print(f"  {len(primary)} entries")

    print(f"Reading {secondary_lang} locres...")
    secondary, _ = read_locres(str(secondary_file))
    print(f"  {len(secondary)} entries")

    classifier = Classifier(rules=cfg.rules, default_rule=cfg.default_rule)
    print("Merging...")
    merged = merge_texts(
        primary, secondary, classifier,
        sep=cfg.dialogue_separator,
        item_sep=cfg.item_separator,
        multiline_sep=cfg.multiline_separator,
    )
    print(f"  {len(merged)} merged entries")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    merged_locres = output_dir / "merged.locres"
    write_locres(merged, str(merged_locres), hashes=primary_hashes)
    print(f"Wrote merged locres: {merged_locres}")

    # Prepare PAK tree
    tree_dir = output_dir / "pak_tree"
    locres_pak_path = f"Arise/Content/Localization/Game/{primary_lang}/Game.locres"
    prepare_pak_tree(
        locres_path=str(merged_locres),
        output_dir=str(tree_dir),
        locres_pak_path=locres_pak_path,
        font_files=[],  # Font files added in future task
    )

    # Build PAK
    pak_output = output_dir / MOD_FILENAME
    print(f"Building PAK: {pak_output}")
    build_pak(str(tree_dir), str(pak_output))
    print("Done!")

    # Auto-install if game-dir provided
    if args.game_dir:
        dest = install_pak(str(pak_output), args.game_dir)
        print(f"Installed to: {dest}")


def cmd_discover(args):
    locres_dir = Path(args.locres_dir)
    report = {}

    for lang_dir in sorted(locres_dir.iterdir()):
        if not lang_dir.is_dir():
            continue
        locres_file = lang_dir / "Game.locres"
        if not locres_file.exists():
            continue

        data, _ = read_locres(str(locres_file))
        lang = lang_dir.name

        ns_summary = {}
        for (ns, key), text in data.items():
            if ns not in ns_summary:
                ns_summary[ns] = {"count": 0, "sample_keys": [], "sample_texts": []}
            ns_summary[ns]["count"] += 1
            if len(ns_summary[ns]["sample_keys"]) < 3:
                ns_summary[ns]["sample_keys"].append(key)
                ns_summary[ns]["sample_texts"].append(text[:80])

        report[lang] = ns_summary
        print(f"\n=== {lang} ({len(data)} entries, {len(ns_summary)} namespaces) ===")
        for ns, info in sorted(ns_summary.items()):
            print(f"  {ns}: {info['count']} entries")
            for k, t in zip(info["sample_keys"], info["sample_texts"]):
                print(f"    {k}: {t}")

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"\nReport saved to: {args.output}")


def cmd_preview(args):
    cfg = load_config(args.config)
    locres_dir = Path(args.locres_dir)
    primary_lang = args.primary or cfg.primary_language
    secondary_lang = args.secondary or cfg.secondary_language

    primary_file = locres_dir / primary_lang / "Game.locres"
    secondary_file = locres_dir / secondary_lang / "Game.locres"
    if not primary_file.exists():
        sys.exit(f"Primary locres not found: {primary_file}")
    if not secondary_file.exists():
        sys.exit(f"Secondary locres not found: {secondary_file}")

    primary, _ = read_locres(str(primary_file))
    secondary, _ = read_locres(str(secondary_file))

    classifier = Classifier(rules=cfg.rules, default_rule=cfg.default_rule)
    merged = merge_texts(
        primary, secondary, classifier,
        sep=cfg.dialogue_separator,
        item_sep=cfg.item_separator,
        multiline_sep=cfg.multiline_separator,
    )

    limit = args.limit or 20
    for i, ((ns, key), text) in enumerate(merged.items()):
        if i >= limit:
            break
        rule = classifier.classify(ns, key)
        print(f"[{ns}:{key}] ({rule})")
        print(f"  {text}")
        print()


def cmd_install(args):
    dest = install_pak(args.pak, args.game_dir)
    print(f"Installed: {dest}")


def cmd_uninstall(args):
    if uninstall_pak(args.game_dir):
        print("Mod removed.")
    else:
        print("No mod found to remove.")


def main():
    from dualsub import __version__

    parser = argparse.ArgumentParser(
        prog="dualsub",
        description="Dual subtitle mod generator for Tales of Arise",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    # generate
    gen = sub.add_parser("generate", help="Generate dual-subtitle mod PAK")
    gen.add_argument("--locres-dir", required=True, help="Dir with en/ and ko/ subdirs containing Game.locres")
    gen.add_argument("--game-dir", help="Game install directory (auto-installs if provided)")
    gen.add_argument("--primary", default=None, help="Primary language code (default: from config)")
    gen.add_argument("--secondary", default=None, help="Secondary language code (default: from config)")
    gen.add_argument("--config", default=None, help="Custom YAML config file")
    gen.add_argument("--output-dir", default="./output", help="Output directory for generated files")
    gen.set_defaults(func=cmd_generate)

    # discover
    disc = sub.add_parser("discover", help="Dump namespace/key inventory from locres files")
    disc.add_argument("--locres-dir", required=True)
    disc.add_argument("--output", default=None, help="Save JSON report to this path")
    disc.set_defaults(func=cmd_discover)

    # preview
    prev = sub.add_parser("preview", help="Preview merge results (dry run)")
    prev.add_argument("--locres-dir", required=True)
    prev.add_argument("--primary", default=None)
    prev.add_argument("--secondary", default=None)
    prev.add_argument("--config", default=None)
    prev.add_argument("--limit", type=int, default=20)
    prev.set_defaults(func=cmd_preview)

    # install
    inst = sub.add_parser("install", help="Install a mod PAK to game directory")
    inst.add_argument("--pak", required=True)
    inst.add_argument("--game-dir", required=True)
    inst.set_defaults(func=cmd_install)

    # uninstall
    uninst = sub.add_parser("uninstall", help="Remove mod PAK from game directory")
    uninst.add_argument("--game-dir", required=True)
    uninst.set_defaults(func=cmd_uninstall)

    args = parser.parse_args()
    args.func(args)
```

- [ ] **Step 4: Run tests**

Run: `py -m pytest tests/test_cli.py -v`
Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add dualsub/cli.py tests/test_cli.py
git commit -m "feat: add CLI with generate, discover, preview, install, and uninstall commands"
```

---

## Task 9: End-to-End Integration Test

**Files:**
- Create: `tests/test_integration.py`

- [ ] **Step 1: Write integration test**

```python
# tests/test_integration.py
import subprocess
import sys
from pathlib import Path
from dualsub.locres_io import read_locres, write_locres


def test_preview_end_to_end(tmp_path):
    """Full pipeline: write locres → preview → verify merged output."""
    locres_dir = tmp_path / "extracted"
    en_dir = locres_dir / "en"
    en_dir.mkdir(parents=True)
    ko_dir = locres_dir / "ko"
    ko_dir.mkdir(parents=True)

    en_data = {
        ("Dialog", "D1"): "Hello",
        ("Dialog", "D2"): "Goodbye",
        ("Item", "I1"): "Sword",
    }
    ko_data = {
        ("Dialog", "D1"): "안녕",
        ("Dialog", "D2"): "잘가",
        ("Item", "I1"): "검",
    }

    write_locres(en_data, str(en_dir / "Game.locres"))
    write_locres(ko_data, str(ko_dir / "Game.locres"))

    # Run preview (doesn't need repak)
    result = subprocess.run(
        [
            sys.executable, "-m", "dualsub", "preview",
            "--locres-dir", str(locres_dir),
            "--primary", "en",
            "--secondary", "ko",
        ],
        capture_output=True, text=True,
        cwd="C:/Users/noel/Documents/GitHub/tales-of-arise-dualsub",
    )
    assert result.returncode == 0
    assert "Hello\n안녕" in result.stdout


def test_discover_reports_namespaces(tmp_path):
    locres_dir = tmp_path / "extracted"
    en_dir = locres_dir / "en"
    en_dir.mkdir(parents=True)

    write_locres(
        {("NS_A", "k1"): "text1", ("NS_B", "k2"): "text2"},
        str(en_dir / "Game.locres"),
    )

    report_file = tmp_path / "report.json"
    result = subprocess.run(
        [
            sys.executable, "-m", "dualsub", "discover",
            "--locres-dir", str(locres_dir),
            "--output", str(report_file),
        ],
        capture_output=True, text=True,
        cwd="C:/Users/noel/Documents/GitHub/tales-of-arise-dualsub",
    )
    assert result.returncode == 0
    assert report_file.exists()

    import json
    report = json.loads(report_file.read_text(encoding="utf-8"))
    assert "en" in report
    assert "NS_A" in report["en"]
    assert "NS_B" in report["en"]
```

- [ ] **Step 2: Run tests**

Run: `py -m pytest tests/test_integration.py -v`
Expected: 2 passed

- [ ] **Step 3: Run full test suite**

Run: `py -m pytest tests/ -v`
Expected: all tests pass

- [ ] **Step 4: Commit**

```bash
git add tests/test_integration.py
git commit -m "test: add end-to-end integration tests for preview and discover"
```

---

## Task 10: LICENSE, README, and Final Polish

**Files:**
- Create: `LICENSE`, `README.md`

- [ ] **Step 1: Create MIT LICENSE**

```
MIT License

Copyright (c) 2026 NoelClay

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

- [ ] **Step 2: Create README.md**

Write a bilingual (Korean + English) README covering:
- What the tool does (dual subtitle mod for Tales of Arise)
- Prerequisites: Python 3.10+, FModel, repak
- Quick start: extract locres → run generate → play
- CLI commands reference
- Configuration
- Legal notice (educational use, no game data distributed)

- [ ] **Step 3: Run full test suite one last time**

Run: `py -m pytest tests/ -v`
Expected: all pass

- [ ] **Step 4: Commit**

```bash
git add LICENSE README.md
git commit -m "docs: add MIT license and bilingual README"
```

---

## Deferred: Font Handler Module

`dualsub/font_handler.py` is listed in the spec but deferred until Stage 0 discovery is complete. The font investigation must determine:
1. Whether culture-restricted sub-fonts block Korean rendering in English locale
2. Which font assets to include in the mod PAK
3. Whether the composite font definition asset needs to be modified

This module will be implemented as a follow-up task after Stage 0 findings are documented.

---

## Post-Implementation: Stage 0 Discovery

After the tool is built, these manual steps use the tool to discover the actual game data:

1. Install FModel, open Tales of Arise PAK files (AES key auto-loaded)
2. Navigate to localization files, export `en/Game.locres` and `ko/Game.locres`
3. Run `python -m dualsub discover --locres-dir ./extracted --output discovery_report.json`
4. Review the namespace/key inventory in the report
5. Update `config/default.yaml` with real namespace→rule mappings
6. Test newline rendering: create a test mod with `"Line1\nLine2"`, install, launch game
7. Investigate font assets in FModel and determine the correct override strategy
8. Commit the verified config and discovery report
