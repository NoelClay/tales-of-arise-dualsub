import argparse
import json
import sys
from pathlib import Path

from dualsub.config import load_config
from dualsub.locres_io import read_locres, write_locres
from dualsub.classifier import Classifier
from dualsub.merger import merge_texts
from dualsub.pak_builder import prepare_pak_tree, build_pak, find_repak
from dualsub.installer import install_pak, uninstall_pak, MOD_FILENAME


def cmd_generate(args):
    cfg = load_config(args.config)
    primary_lang = args.primary or cfg.primary_language
    secondary_lang = args.secondary or cfg.secondary_language
    locres_dir = Path(args.locres_dir)

    primary_file = locres_dir / primary_lang / "Game.locres"
    secondary_file = locres_dir / secondary_lang / "Game.locres"

    if not primary_file.exists():
        sys.exit(f"Primary locres not found: {primary_file}")
    if not secondary_file.exists():
        sys.exit(f"Secondary locres not found: {secondary_file}")

    print(f"Reading {primary_lang} locres...")
    primary, primary_hashes = read_locres(str(primary_file))
    print(f"  {len(primary)} entries")

    print(f"Reading {secondary_lang} locres...")
    secondary, _ = read_locres(str(secondary_file))
    print(f"  {len(secondary)} entries")

    classifier = Classifier(rules=cfg.rules, default_rule=cfg.default_rule)
    print("Merging...")
    merged = merge_texts(
        primary, secondary, classifier,
        sep=cfg.dialogue_separator,
        item_sep=cfg.item_separator,
        multiline_sep=cfg.multiline_separator,
    )
    print(f"  {len(merged)} merged entries")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    merged_locres = output_dir / "merged.locres"
    write_locres(merged, str(merged_locres), hashes=primary_hashes)
    print(f"Wrote merged locres: {merged_locres}")

    # Prepare PAK tree
    tree_dir = output_dir / "pak_tree"
    locres_pak_path = f"Arise/Content/Localization/Game/{primary_lang}/Game.locres"
    prepare_pak_tree(
        locres_path=str(merged_locres),
        output_dir=str(tree_dir),
        locres_pak_path=locres_pak_path,
        font_files=[],
    )

    # Build PAK
    pak_output = output_dir / MOD_FILENAME
    print(f"Building PAK: {pak_output}")
    build_pak(str(tree_dir), str(pak_output))
    print("Done!")

    # Auto-install if game-dir provided
    if args.game_dir:
        dest = install_pak(str(pak_output), args.game_dir)
        print(f"Installed to: {dest}")


def cmd_discover(args):
    locres_dir = Path(args.locres_dir)
    if not locres_dir.exists():
        sys.exit(f"Directory not found: {locres_dir}")

    report = {}

    for lang_dir in sorted(locres_dir.iterdir()):
        if not lang_dir.is_dir():
            continue
        locres_file = lang_dir / "Game.locres"
        if not locres_file.exists():
            continue

        data, _ = read_locres(str(locres_file))
        lang = lang_dir.name

        ns_summary = {}
        for (ns, key), text in data.items():
            if ns not in ns_summary:
                ns_summary[ns] = {"count": 0, "sample_keys": [], "sample_texts": []}
            ns_summary[ns]["count"] += 1
            if len(ns_summary[ns]["sample_keys"]) < 3:
                ns_summary[ns]["sample_keys"].append(key)
                ns_summary[ns]["sample_texts"].append(text[:80])

        report[lang] = ns_summary
        print(f"\n=== {lang} ({len(data)} entries, {len(ns_summary)} namespaces) ===")
        for ns, info in sorted(ns_summary.items()):
            print(f"  {ns}: {info['count']} entries")
            for k, t in zip(info["sample_keys"], info["sample_texts"]):
                print(f"    {k}: {t}")

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"\nReport saved to: {args.output}")


def cmd_preview(args):
    cfg = load_config(args.config)
    locres_dir = Path(args.locres_dir)
    primary_lang = args.primary or cfg.primary_language
    secondary_lang = args.secondary or cfg.secondary_language

    primary_file = locres_dir / primary_lang / "Game.locres"
    secondary_file = locres_dir / secondary_lang / "Game.locres"
    if not primary_file.exists():
        sys.exit(f"Primary locres not found: {primary_file}")
    if not secondary_file.exists():
        sys.exit(f"Secondary locres not found: {secondary_file}")

    primary, _ = read_locres(str(primary_file))
    secondary, _ = read_locres(str(secondary_file))

    classifier = Classifier(rules=cfg.rules, default_rule=cfg.default_rule)
    merged = merge_texts(
        primary, secondary, classifier,
        sep=cfg.dialogue_separator,
        item_sep=cfg.item_separator,
        multiline_sep=cfg.multiline_separator,
    )

    limit = args.limit or 20
    for i, ((ns, key), text) in enumerate(merged.items()):
        if i >= limit:
            break
        rule = classifier.classify(ns, key)
        print(f"[{ns}:{key}] ({rule})")
        print(f"  {text}")
        print()


def cmd_install(args):
    dest = install_pak(args.pak, args.game_dir)
    print(f"Installed: {dest}")


def cmd_uninstall(args):
    if uninstall_pak(args.game_dir):
        print("Mod removed.")
    else:
        print("No mod found to remove.")


def main():
    from dualsub import __version__

    parser = argparse.ArgumentParser(
        prog="dualsub",
        description="Dual subtitle mod generator for Tales of Arise",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    # generate
    gen = sub.add_parser("generate", help="Generate dual-subtitle mod PAK")
    gen.add_argument("--locres-dir", required=True, help="Dir with en/ and ko/ subdirs containing Game.locres")
    gen.add_argument("--game-dir", help="Game install directory (auto-installs if provided)")
    gen.add_argument("--primary", default=None, help="Primary language code (default: from config)")
    gen.add_argument("--secondary", default=None, help="Secondary language code (default: from config)")
    gen.add_argument("--config", default=None, help="Custom YAML config file")
    gen.add_argument("--output-dir", default="./output", help="Output directory for generated files")
    gen.set_defaults(func=cmd_generate)

    # discover
    disc = sub.add_parser("discover", help="Dump namespace/key inventory from locres files")
    disc.add_argument("--locres-dir", required=True)
    disc.add_argument("--output", default=None, help="Save JSON report to this path")
    disc.set_defaults(func=cmd_discover)

    # preview
    prev = sub.add_parser("preview", help="Preview merge results (dry run)")
    prev.add_argument("--locres-dir", required=True)
    prev.add_argument("--primary", default=None)
    prev.add_argument("--secondary", default=None)
    prev.add_argument("--config", default=None)
    prev.add_argument("--limit", type=int, default=20)
    prev.set_defaults(func=cmd_preview)

    # install
    inst = sub.add_parser("install", help="Install a mod PAK to game directory")
    inst.add_argument("--pak", required=True)
    inst.add_argument("--game-dir", required=True)
    inst.set_defaults(func=cmd_install)

    # uninstall
    uninst = sub.add_parser("uninstall", help="Remove mod PAK from game directory")
    uninst.add_argument("--game-dir", required=True)
    uninst.set_defaults(func=cmd_uninstall)

    args = parser.parse_args()
    args.func(args)
