"""Look up English definitions in Open English WordNet (2025 edition, JSON release).

Data layout under data/oewn/:
    entries-<letter>.json   lemma -> {pos: {"sense": [{"id", "synset"}, ...]}}
    <lexfile>.json          synset_id -> {"definition": [...], "example": [...], ...}
                            (noun.animal.json, verb.motion.json, adj.all.json, ...)

Synsets are split across ~70 lexicographer-file JSONs with no single index,
so we merge every non-"entries-*" JSON into one synset_id -> data dict once,
then look up by lemma via the appropriate entries-<letter> file.
"""
import glob
import json
import os

OEWN_DIR = "data/oewn"

# Glossary POS tags -> OEWN's single-letter POS codes.
POS_MAP = {
    "Noun": "n", "Proper noun": "n",
    "Verb": "v",
    "Adjective": "a",
    "Adverb": "r",
}

_synsets = None
_entries_cache = {}


def _load_synsets():
    global _synsets
    if _synsets is not None:
        return _synsets
    _synsets = {}
    for path in glob.glob(os.path.join(OEWN_DIR, "*.json")):
        if os.path.basename(path).startswith("entries-"):
            continue
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and data and isinstance(next(iter(data.values())), dict):
            _synsets.update(data)
    return _synsets


def _entries_file_for(lemma):
    first = lemma[0].lower()
    letter = first if first.isalpha() else "0"
    path = os.path.join(OEWN_DIR, f"entries-{letter}.json")
    if path not in _entries_cache:
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                _entries_cache[path] = json.load(f)
        else:
            _entries_cache[path] = {}
    return _entries_cache[path]


def _example_text(ex):
    """Example entries are either a plain string or {"source", "text"}."""
    return ex.get("text", "") if isinstance(ex, dict) else ex


def lookup(lemma, glossary_pos=None):
    """Return a list of {"pos", "definition", "examples"} dicts for `lemma`,
    one per matching sense/synset. Empty list if OEWN has no entry.

    If glossary_pos maps to a known OEWN POS code, only that POS is searched;
    otherwise all POS entries for the lemma are returned (ambiguous but
    better than nothing).
    """
    entries = _entries_file_for(lemma)
    entry = entries.get(lemma)
    if not entry:
        return []

    synsets = _load_synsets()
    wanted_pos = POS_MAP.get(glossary_pos)
    pos_keys = [wanted_pos] if wanted_pos and wanted_pos in entry else list(entry.keys())

    results = []
    for pos_key in pos_keys:
        for sense in entry.get(pos_key, {}).get("sense", []):
            synset = synsets.get(sense.get("synset"))
            if not synset:
                continue
            results.append({
                "pos": pos_key,
                "definition": "; ".join(synset.get("definition", [])),
                "examples": [_example_text(ex) for ex in synset.get("example", [])],
            })
    return results


if __name__ == "__main__":
    for word in ("horse", "run", "beautiful"):
        senses = lookup(word)
        print(f"{word}: {len(senses)} sense(s)")
        for s in senses[:2]:
            print(f"  ({s['pos']}) {s['definition']}")
