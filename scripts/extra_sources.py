"""Loaders for supplementary CLARIN datasets (all CC BY 4.0), layered on top
of the core glossary 21.09 + BÍN + OEWN/ÍNO pipeline:

    Idiomatic Expressions 22.09      -- 1,000 IS<->EN idioms (ISLEX-derived)
    Translations of institutions,
      companies and titles 22.01     -- 2,480 IS<->EN official name pairs
    cities_is2en                     -- 192 IS->EN city name pairs
    countries_is2iso                 -- 312 IS country name -> ISO 3166-1 code
    isprep4cc                        -- preposition per ISO country code
    isprep4isloc                     -- preposition per IS place name

Institutions and cities are folded into the main pair list (same shape as
glossary pairs, so grouping/ranking code doesn't need to change). Idioms and
the country/place preposition data are annotations attached at render time,
not translation pairs, so they're exposed as lookup functions instead.
"""
import csv
import json
import os

IDIOMS_TSV = "data/idioms/Idiomatic_expressions.tsv"
INSTITUTIONS_CSV = "data/institutions.csv"
CITIES_JSON = "data/cities_is2en.json"
COUNTRIES_JSON = "data/countries_is2iso.json"
ISPREP_CC_JSON = "data/isprep4cc.json"
ISPREP_ISLOC_JSON = "data/isprep4isloc.json"

# Extra-source pairs are official/curated, so they outrank ordinary glossary
# candidates when merged into the same is2en/en2is-score-sorted list.
EXTRA_PAIR_SCORE = 1.0


def _split_multi(value):
    return [v.strip() for v in value.split("::") if v.strip()] if value else []


def load_institution_pairs():
    """Institutions/companies/titles CSV -> list of glossary-shaped pairs."""
    if not os.path.exists(INSTITUTIONS_CSV):
        return []
    pairs = []
    with open(INSTITUTIONS_CSV, encoding="latin-1", newline="") as f:
        for row in csv.reader(f, delimiter=";"):
            if len(row) < 6 or row[4] != "EN":
                continue
            is_names = [row[0]] + _split_multi(row[1]) if row[0] else _split_multi(row[1])
            en_names = [row[5]] + _split_multi(row[6]) if row[5] else _split_multi(row[6])
            for is_name in is_names:
                for en_name in en_names:
                    pairs.append({
                        "is": is_name, "en": en_name, "is_pos": None, "en_pos": None,
                        "is2en_score": EXTRA_PAIR_SCORE, "en2is_score": EXTRA_PAIR_SCORE,
                    })
    return pairs


def load_city_pairs():
    if not os.path.exists(CITIES_JSON):
        return []
    with open(CITIES_JSON, encoding="utf-8") as f:
        cities = json.load(f)
    return [
        {"is": is_name, "en": en_name, "is_pos": "Proper noun", "en_pos": "Proper noun",
         "is2en_score": EXTRA_PAIR_SCORE, "en2is_score": EXTRA_PAIR_SCORE}
        for is_name, en_name in cities.items()
    ]


def load_extra_pairs():
    """All supplementary translation pairs (institutions + cities), in the
    same shape as parse_glossary.load_pairs() output, ready to concatenate."""
    return load_institution_pairs() + load_city_pairs()


_idiom_index = None


def load_idiom_index():
    """Icelandic keyword (lowercased, from the TSV's lemmatized keyword
    column) -> list of idiom dicts. Multiple keywords per idiom are pipe-
    separated in the source; each gets its own index entry."""
    global _idiom_index
    if _idiom_index is not None:
        return _idiom_index
    _idiom_index = {}
    if not os.path.exists(IDIOMS_TSV):
        return _idiom_index
    with open(IDIOMS_TSV, encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            idiom = {
                "is_idiom": row["Source idiom"],
                "en_idiom": row["Target idiom"],
                "is_sense": row["Source sense"],
                "en_sense": row["Target sense"],
            }
            for kw in row["Keywords"].split("|"):
                kw = kw.strip().lower()
                if kw:
                    _idiom_index.setdefault(kw, []).append(idiom)
    return _idiom_index


def idioms_for(lemma):
    return load_idiom_index().get(lemma.lower(), [])


_country_info = None
_place_prep = None


def load_country_info():
    """Icelandic country name (exact case, as published) -> {"iso": code,
    "prep": preposition|None}. Deliberately NOT case-folded: Icelandic place
    names are frequently capitalized common nouns (e.g. the farm/place
    "Hestur" vs. the common noun "hestur", horse) — case-insensitive
    matching would wrongly attach a geo note to the common noun."""
    global _country_info
    if _country_info is not None:
        return _country_info
    _country_info = {}
    countries = {}
    if os.path.exists(COUNTRIES_JSON):
        with open(COUNTRIES_JSON, encoding="utf-8") as f:
            countries = json.load(f)
    preps_by_iso = {}
    if os.path.exists(ISPREP_CC_JSON):
        with open(ISPREP_CC_JSON, encoding="utf-8") as f:
            preps_by_iso = json.load(f)
    for is_name, iso in countries.items():
        _country_info[is_name] = {"iso": iso, "prep": preps_by_iso.get(iso)}
    return _country_info


def load_place_prep():
    """Same case-sensitivity reasoning as load_country_info() above."""
    global _place_prep
    if _place_prep is not None:
        return _place_prep
    _place_prep = {}
    if os.path.exists(ISPREP_ISLOC_JSON):
        with open(ISPREP_ISLOC_JSON, encoding="utf-8") as f:
            _place_prep = json.load(f)
    return _place_prep


def geo_note_for(lemma):
    """Return a short usage note for an Icelandic country/place name, e.g.
    'Forsetning: í (ISO: FR)' or 'Forsetning: á', or None if `lemma` isn't
    a known country/place name.

    Only the bare preposition is available from the source data, not an
    inflected form of the name (that needs the dative/etc. case, which
    isn't provided here) — so we state the preposition on its own rather
    than gluing it to the uninflected headword, which would read as
    ungrammatical Icelandic (e.g. "í Frakkland" instead of "í Frakklandi").
    """
    country = load_country_info().get(lemma)
    if country:
        prep = country.get("prep")
        iso = country.get("iso")
        prep_str = f"Forsetning: {prep}. " if prep else ""
        return f"{prep_str}(ISO: {iso})".strip()
    prep = load_place_prep().get(lemma)
    if prep:
        return f"Forsetning: {prep}"
    return None
