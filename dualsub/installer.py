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
