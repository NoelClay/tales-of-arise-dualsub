from pathlib import Path
from pylocres import LocresFile, Namespace, Entry, LocresVersion, entry_hash

# Key = (namespace, key), Value = (text, source_hash)
LocresKey = tuple[str, str]
StringDict = dict[LocresKey, str]
HashDict = dict[LocresKey, int]


def read_locres(path: str) -> tuple[StringDict, HashDict]:
    """Read a .locres file. Returns (strings_dict, hashes_dict)."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Locres file not found: {path}")

    locres = LocresFile()
    locres.read(str(p))

    strings: StringDict = {}
    hashes: HashDict = {}
    for ns in locres:
        for entry in ns:
            key = (ns.name, entry.key)
            strings[key] = entry.translation
            hashes[key] = entry.hash
    return strings, hashes


def write_locres(
    data: StringDict,
    path: str,
    hashes: HashDict | None = None,
) -> None:
    """Write a .locres file. Uses original source hashes if provided."""
    locres = LocresFile()
    locres.version = LocresVersion.Optimized

    namespaces: dict[str, Namespace] = {}
    for (ns_name, key), text in data.items():
        if not text:
            continue
        if ns_name not in namespaces:
            ns = Namespace(ns_name)
            namespaces[ns_name] = ns
            locres.add(ns)
        # Preserve original source hash if available, else compute from text
        h = hashes.get((ns_name, key), entry_hash(text)) if hashes else entry_hash(text)
        entry = Entry(key=key, translation=text, value=h, is_hash=True)
        namespaces[ns_name].add(entry)

    locres.write(str(path))
