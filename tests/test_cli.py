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
