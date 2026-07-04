"""Parse the CLARIN English-Icelandic/Icelandic-English glossary 21.09 TSV.

File structure (see data/READ.ME for the full description):
    1  Icelandic
    2  English
    3  Icelandic POS
    4  English POS
    5  single-/multiword unit ("1to1", "1ton", "nto1", ...)
    6-11  extraction-method hit counts (embeddings, MT, pivoting, corpora...)
    12  Icelandic->English score  (candidate rank within IS headword)
    13  English->Icelandic score  (candidate rank within EN headword)

Scores for a given source word sum to 1.0 across its candidate translations,
so they're a direct ranking signal — no separate frequency data needed.
"""
import csv
from collections import defaultdict

GLOSSARY_TSV = "data/IS-EN_glossary.tsv"

# Rows where POS on both sides is NULL and the headword is pure punctuation
# are inflection/embedding noise, not real dictionary entries.
_PUNCT_ONLY = lambda s: s and all(not c.isalnum() for c in s)

MAX_HEADWORD_LEN = 200


def _is_degenerate(word):
    """Filter out corpus-alignment artifacts like "Red, red, red, red, ..."
    (a real row in the glossary, 1274 chars long) that break Apple's
    DictionaryDevelopmentKit key-text parser outright (not just a slow
    "long key text" warning — a hard build failure). Heuristic: an
    overlong comma-separated headword where most tokens repeat.
    """
    if len(word) > MAX_HEADWORD_LEN:
        return True
    if word.count(",") < 5:
        return False
    tokens = [t.strip().lower() for t in word.split(",") if t.strip()]
    if len(tokens) < 6:
        return False
    most_common_count = max(tokens.count(t) for t in set(tokens))
    return most_common_count / len(tokens) > 0.5


def _norm_pos(raw):
    return None if raw in ("", "NULL") else raw


def load_pairs(min_score=0.0):
    """Return a flat list of pair dicts:
        {"is": str, "en": str, "is_pos": str|None, "en_pos": str|None,
         "is2en_score": float, "en2is_score": float}
    Filters out pure-punctuation headwords on both sides (glossary includes
    tokenization artifacts like "..." <-> "...").
    """
    pairs = []
    with open(GLOSSARY_TSV, encoding="utf-8") as f:
        reader = csv.reader(f, delimiter="\t")
        for row in reader:
            if len(row) < 13:
                continue
            is_word, en_word, is_pos, en_pos = row[0], row[1], row[2], row[3]
            if _PUNCT_ONLY(is_word) and _PUNCT_ONLY(en_word):
                continue
            if _is_degenerate(is_word) or _is_degenerate(en_word):
                continue
            try:
                is2en_score = float(row[11])
                en2is_score = float(row[12])
            except ValueError:
                continue
            if is2en_score < min_score and en2is_score < min_score:
                continue
            pairs.append({
                "is": is_word,
                "en": en_word,
                "is_pos": _norm_pos(is_pos),
                "en_pos": _norm_pos(en_pos),
                "is2en_score": is2en_score,
                "en2is_score": en2is_score,
            })
    return pairs


def group_is_to_en(pairs):
    """Icelandic headword -> candidate English translations, best score first."""
    grouped = defaultdict(list)
    for p in pairs:
        grouped[p["is"]].append(p)
    for is_word in grouped:
        grouped[is_word].sort(key=lambda p: p["is2en_score"], reverse=True)
    return grouped


def group_en_to_is(pairs):
    """English headword -> candidate Icelandic translations, best score first."""
    grouped = defaultdict(list)
    for p in pairs:
        grouped[p["en"]].append(p)
    for en_word in grouped:
        grouped[en_word].sort(key=lambda p: p["en2is_score"], reverse=True)
    return grouped


if __name__ == "__main__":
    pairs = load_pairs()
    print(f"Loaded {len(pairs)} pairs (of 232,950 raw rows)")
    is2en = group_is_to_en(pairs)
    en2is = group_en_to_is(pairs)
    print(f"{len(is2en)} distinct Icelandic headwords, {len(en2is)} distinct English headwords")
