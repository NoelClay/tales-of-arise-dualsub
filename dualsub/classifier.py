from fnmatch import fnmatch


class Classifier:
    def __init__(self, rules: dict[str, str], default_rule: str):
        self._rules = list(rules.items())
        self._default = default_rule

    def classify(self, namespace: str, key: str) -> str:
        for pattern, rule in self._rules:
            if fnmatch(namespace, pattern):
                return rule
        return self._default
