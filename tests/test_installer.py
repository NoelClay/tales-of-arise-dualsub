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
