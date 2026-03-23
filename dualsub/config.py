from dataclasses import dataclass, field
from pathlib import Path
import yaml

VALID_RULES = {"dual_line", "single_line", "secondary_only"}
_DEFAULT_CONFIG = Path(__file__).resolve().parent.parent / "config" / "default.yaml"


@dataclass
class Config:
    primary_language: str = "en"
    secondary_language: str = "ko"
    default_rule: str = "dual_line"
    dialogue_separator: str = "\n"
    item_separator: str = " / "
    multiline_separator: str = "\n━━━\n"
    rules: dict[str, str] = field(default_factory=dict)


def load_config(path: str | None = None) -> Config:
    config_path = Path(path) if path else _DEFAULT_CONFIG
    if config_path.exists():
        with open(config_path, encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    else:
        data = {}

    cfg = Config(
        primary_language=data.get("primary_language", "en"),
        secondary_language=data.get("secondary_language", "ko"),
        default_rule=data.get("default_rule", "dual_line"),
        dialogue_separator=data.get("dialogue_separator", "\n"),
        item_separator=data.get("item_separator", " / "),
        multiline_separator=data.get("multiline_separator", "\n━━━\n"),
        rules=data.get("rules") or {},
    )

    if cfg.default_rule not in VALID_RULES:
        raise ValueError(
            f"Invalid default_rule: '{cfg.default_rule}'. Must be one of {VALID_RULES}"
        )
    for pattern, rule in cfg.rules.items():
        if rule not in VALID_RULES:
            raise ValueError(
                f"Invalid rule '{rule}' for pattern '{pattern}'. Must be one of {VALID_RULES}"
            )

    return cfg
