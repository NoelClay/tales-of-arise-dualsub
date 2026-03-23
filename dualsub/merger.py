from dualsub.classifier import Classifier

StringDict = dict[tuple[str, str], str]


def merge_texts(
    primary: StringDict,
    secondary: StringDict,
    classifier: Classifier,
    sep: str = "\n",
    item_sep: str = " / ",
    multiline_sep: str = "\n━━━\n",
) -> StringDict:
    all_keys = sorted(set(primary.keys()) | set(secondary.keys()))
    result: StringDict = {}

    for key in all_keys:
        namespace, entry_key = key
        en = primary.get(key, "")
        ko = secondary.get(key, "")
        rule = classifier.classify(namespace, entry_key)
        result[key] = _apply_rule(rule, en, ko, sep, item_sep, multiline_sep)

    return result


def _apply_rule(
    rule: str, en: str, ko: str,
    sep: str, item_sep: str, multiline_sep: str,
) -> str:
    if not en and not ko:
        return ""

    if rule == "secondary_only":
        return ko if ko else en

    if not ko:
        return en
    if not en:
        return ko

    if rule == "single_line":
        return f"{en}{item_sep}{ko}"

    # dual_line
    if "\n" in en or "\n" in ko:
        return f"{en}{multiline_sep}{ko}"
    return f"{en}{sep}{ko}"
