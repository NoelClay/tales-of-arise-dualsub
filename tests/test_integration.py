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
