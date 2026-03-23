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
