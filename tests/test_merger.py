from dualsub.merger import merge_texts
from dualsub.classifier import Classifier


def test_dual_line_merge(sample_en_strings, sample_ko_strings):
    classifier = Classifier(rules={}, default_rule="dual_line")
    result = merge_texts(sample_en_strings, sample_ko_strings, classifier, sep="\n")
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
    assert result[("ST_Dialog", "DLG_MULTILINE")] == "Line one.\nLine two."


def test_ko_only_key_preserved(sample_en_strings, sample_ko_strings):
    classifier = Classifier(rules={}, default_rule="dual_line")
    result = merge_texts(sample_en_strings, sample_ko_strings, classifier, sep="\n")
    assert result[("ST_Battle", "SKL_001")] == "마신검"


def test_multiline_source_uses_visual_separator(sample_en_strings, sample_ko_strings):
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
