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
    cmd = [repak, "pack", "--version", version, str(tree_dir), str(output_pak)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"repak failed:\n{result.stderr}")
