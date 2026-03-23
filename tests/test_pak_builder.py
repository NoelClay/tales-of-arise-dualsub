from unittest.mock import patch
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
    with patch("dualsub.pak_builder.shutil.which", return_value=None):
        result = find_repak()
        assert result is None
