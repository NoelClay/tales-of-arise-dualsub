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
