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
    assert c.classify("ST_UI_Menu", "key") == "dual_line"


def test_empty_rules():
    c = Classifier(rules={}, default_rule="secondary_only")
    assert c.classify("Anything", "key") == "secondary_only"
