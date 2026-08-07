#!/usr/bin/env python3
"""Build Apple Dictionary source XML + plist bundles for the
Icelandic-English / English-Icelandic dictionary.

Two directions, several sources, split licensing — see LICENSE before
distributing anything built with --with-ino.

    IcelandicEnglish:  glossary + institutions/cities pairs (all CC BY 4.0)
                       + BÍN on the IS headword + OEWN definitions on the EN
                       candidate translations + idiom/geo annotations.
                       Always redistributable.

    EnglishIcelandic:  glossary + institutions/cities pairs (CC BY 4.0)
                       + BÍN on the IS candidate translations + idiom/geo
                       annotations. Redistributable (base build).

    EnglishIcelandic, --with-ino: additionally attaches ÍNO definitions
                       (CC BY-NC-ND 4.0) to the IS candidate translations.
                       LOCAL BUILD ONLY. Never commit or publish this
                       bundle. Written to src/generated/local_bundles.txt,
                       never to bundles.txt.

Morphology/definition/idiom blocks render as always-visible <div>s by
default (the ancient-greek-dictionary "no fold" style). Pass --fold for the
older collapsible <details> presentation instead.

Usage:
    python scripts/build_dict.py --direction is2en
    python scripts/build_dict.py --direction en2is
    python scripts/build_dict.py --direction en2is --with-ino
    python scripts/build_dict.py --all               # both, base only
    python scripts/build_dict.py --all --with-ino     # both + enriched en2is
"""
import argparse
import html
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_glossary import load_pairs, group_is_to_en, group_en_to_is
import extra_sources


def load_all_pairs(min_score=0.0):
    """Glossary pairs plus the institutions/cities supplementary pairs
    (extra_sources.py), deduped on (is, en). Extra-source pairs are
    official/curated so they're added even below min_score's cutoff would
    otherwise imply — min_score only filters the glossary's own machine-
    generated long tail.
    """
    pairs = load_pairs(min_score=min_score)
    seen = {(p["is"], p["en"]) for p in pairs}
    for extra in extra_sources.load_extra_pairs():
        key = (extra["is"], extra["en"])
        if key not in seen:
            seen.add(key)
            pairs.append(extra)
    return pairs

OUT_DIR = "src/generated"
MIN_SCORE = 0.05  # drop low-confidence long-tail candidates as noise

# Glossary POS strings -> BÍN's paradigm-table category codes.
BIN_POS_MAP = {
    "Noun": "no", "Proper noun": "no",
    "Verb": "so",
    "Adjective": "lo",
}

def _display_name(bundle):
    base = "Ís-en" if bundle.startswith("IcelandicEnglish") else "En-ís"
    if bundle.endswith("ENRICHED"):
        base += "+"
    return base

PLIST_TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>{region}</string>
    <key>CFBundleIdentifier</key>
    <string>com.apple.dictionary.{bundle_id}</string>
    <key>CFBundleName</key>
    <string>{display_name}</string>
    <key>CFBundleDisplayName</key>
    <string>{display_name}</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0</string>
    <key>DCSDictionaryCopyright</key>
    <string>{copyright}</string>
    <key>DCSDictionaryManufacturerName</key>
    <string>Jónatan Sólon and contributors</string>
    <key>DCSDictionaryFrontMatterWindowSize</key>
    <string>0.5</string>
</dict>
</plist>
"""

# BÍN's license requires this credit verbatim. DO NOT edit, paraphrase,
# translate, abbreviate, or reflow these two lines — including not
# rewrapping them to satisfy a linter's line-length rule. See CREDITS.md.
BIN_CREDIT = (
    "Beygingarlýsing íslensks nútímamáls. Stofnun Árna Magnússonar í íslenskum fræðum.\n"
    "Höfundur og ritstjóri Kristín Bjarnadóttir."
)

COPYRIGHT_BASE = (
    "Contains data from the Árni Magnússon Institute for Icelandic Studies "
    "(glossary 21.09, CC BY 4.0) and the Open English WordNet (CC BY 4.0). "
    "Inflection data from BÍN, licensed CC BY-SA 4.0 and accessed via the "
    "islenska package (Miðeind ehf.); this bundle is therefore distributed "
    "under CC BY-SA 4.0.\n\n" + BIN_CREDIT
)
# Separated by a blank line so nothing runs on from the verbatim BÍN credit.
COPYRIGHT_ENRICHED = COPYRIGHT_BASE + (
    "\n\nAdditionally enriched with ÍNO (CC BY-NC-ND 4.0) — personal, "
    "non-commercial use only. Do not redistribute this bundle."
)


def _bin_instance():
    try:
        from islenska import Bin
    except ImportError:
        print("  [!] `islenska` not installed — skipping BÍN morphology (pip install islenska)")
        return None
    return Bin()


def _paradigm(b, bin_cache, lemma, glossary_pos, fold=False):
    """Cached BÍN paradigm lookup -> (html, sorted_forms)."""
    pos_cat = BIN_POS_MAP.get(glossary_pos)
    if not b or not pos_cat:
        return "", []
    key = f"{lemma}|{pos_cat}|{fold}"
    if key not in bin_cache:
        import bin_morphology
        paradigm_html, forms = bin_morphology.build_paradigm(b, lemma, pos_cat, fold=fold)
        bin_cache[key] = (paradigm_html, sorted(forms))
    return bin_cache[key]


def _wrap(css_class, summary, inner_html, fold):
    """Renders an always-visible <div>+<h4> block by default (the
    ancient-greek-dictionary "no fold" style — morphology/definition/idiom content
    is always visible, no click-to-expand). Set fold=True for the old
    collapsible <details> drawer instead."""
    if fold:
        return f'<details class="{css_class}"><summary>{summary}</summary><ul>{inner_html}</ul></details>'
    return f'<div class="{css_class} no-fold"><h4 class="drawer-title">{summary}</h4><ul>{inner_html}</ul></div>'


def _oewn_block(lemma, glossary_pos, fold=False):
    import oewn_lookup
    senses = oewn_lookup.lookup(lemma, glossary_pos)
    if not senses:
        return ""
    items = []
    for s in senses[:3]:
        ex = f" <i>\"{html.escape(s['examples'][0], quote=False)}\"</i>" if s.get("examples") else ""
        items.append(f"<li>{html.escape(s['definition'], quote=False)}{ex}</li>")
    return _wrap("oewn", "Definition (OEWN)", "".join(items), fold)


def _ino_block(lemma, fold=False):
    import ino_lookup
    senses = ino_lookup.lookup(lemma)
    if not senses:
        return ""
    items = []
    for s in senses[:3]:
        for d in s["definitions"][:2]:
            items.append(f"<li>{html.escape(d, quote=False)}</li>")
    if not items:
        return ""
    return _wrap("ino", "Skilgreining (ÍNO)", "".join(items), fold)


def _idiom_block(is_lemma, fold=False):
    """Idioms are indexed by Icelandic keyword, so this works whether
    `is_lemma` is the IS→EN headword or an EN→IS candidate translation."""
    idioms = extra_sources.idioms_for(is_lemma)
    if not idioms:
        return ""
    items = []
    for idiom in idioms[:5]:
        items.append(
            f"<li><b>{html.escape(idiom['is_idiom'], quote=False)}</b> — {html.escape(idiom['en_idiom'], quote=False)}"
            f"<br/><span class='idiom-sense'>{html.escape(idiom['is_sense'], quote=False)} — {html.escape(idiom['en_sense'], quote=False)}</span></li>"
        )
    return _wrap("idioms", "Orðasambönd", "".join(items), fold)


def _geo_note(is_lemma):
    note = extra_sources.geo_note_for(is_lemma)
    return f'<div class="geo-note">{html.escape(note, quote=False)}</div>' if note else ""


def _merge_bundle_list(path, new_bundles):
    """bundles.txt/local_bundles.txt list which bundles a Makefile `make
    install`/`install-local` pass should build. Merge rather than overwrite
    so e.g. a --direction is2en run followed by a --direction en2is run
    doesn't wipe out the first invocation's bundle name."""
    existing = []
    if os.path.exists(path):
        with open(path) as f:
            existing = [line.strip() for line in f if line.strip()]
    merged = existing + [b for b in new_bundles if b not in existing]
    with open(path, "w") as f:
        f.write("\n".join(merged) + ("\n" if merged else ""))


def _write(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def _entry(idx, headword, gram, body_html, index_forms=None):
    gram_html = f" <span class='gram'>({html.escape(gram, quote=False)})</span>" if gram else ""
    index_tags = f'<d:index d:value="{html.escape(headword)}"/>'
    for form in index_forms or []:
        if form != headword:
            index_tags += f'<d:index d:value="{html.escape(form)}"/>'
    return f"""
    <d:entry id="entry_{idx}" d:title="{html.escape(headword)}">
        {index_tags}
        <h1>{html.escape(headword, quote=False)}{gram_html}</h1>
        {body_html}
    </d:entry>
    """


def build_is2en(pairs, out_path, limit=None, fold=False):
    grouped = group_is_to_en(pairs)
    b = _bin_instance()
    bin_cache = {}

    xml_out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<d:dictionary xmlns="http://www.w3.org/1999/xhtml" xmlns:d="http://www.apple.com/DTDs/DictionaryService-1.0.rng">',
    ]
    idx = 0
    for is_word in sorted(grouped.keys(), key=str.lower):
        if limit and idx >= limit:
            break
        candidates = grouped[is_word]
        idx += 1
        top = candidates[0]
        paradigm_html, forms = _paradigm(b, bin_cache, is_word, top["is_pos"], fold=fold)
        idiom_html = _idiom_block(is_word, fold=fold)
        geo_html = _geo_note(is_word)

        items = []
        for c in candidates:
            gram = f" <span class='gram'>({html.escape(c['en_pos'], quote=False)})</span>" if c["en_pos"] else ""
            oewn_html = _oewn_block(c["en"], c["en_pos"], fold=fold)
            items.append(f"<li>{html.escape(c['en'], quote=False)}{gram}{oewn_html}</li>")

        gram = top["is_pos"] or ""
        body = f"<ol class='translations'>{''.join(items)}</ol>{geo_html}{idiom_html}{paradigm_html}"
        xml_out.append(_entry(idx, is_word, gram, body, index_forms=forms))

    xml_out.append("</d:dictionary>")
    _write(out_path, xml_out)
    return idx


def build_en2is(pairs, out_path, with_ino=False, limit=None, fold=False):
    grouped = group_en_to_is(pairs)
    b = _bin_instance()
    bin_cache = {}

    xml_out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<d:dictionary xmlns="http://www.w3.org/1999/xhtml" xmlns:d="http://www.apple.com/DTDs/DictionaryService-1.0.rng">',
    ]
    idx = 0
    for en_word in sorted(grouped.keys(), key=str.lower):
        if limit and idx >= limit:
            break
        candidates = grouped[en_word]
        idx += 1
        top = candidates[0]

        items = []
        for c in candidates:
            gram = f" <span class='gram'>({html.escape(c['is_pos'], quote=False)})</span>" if c["is_pos"] else ""
            paradigm_html, _forms = _paradigm(b, bin_cache, c["is"], c["is_pos"], fold=fold)
            ino_html = _ino_block(c["is"], fold=fold) if with_ino else ""
            idiom_html = _idiom_block(c["is"], fold=fold)
            geo_html = _geo_note(c["is"])
            items.append(f"<li>{html.escape(c['is'], quote=False)}{gram}{ino_html}{geo_html}{idiom_html}{paradigm_html}</li>")

        gram = top["en_pos"] or ""
        body = f"<ol class='translations'>{''.join(items)}</ol>"
        xml_out.append(_entry(idx, en_word, gram, body))

    xml_out.append("</d:dictionary>")
    _write(out_path, xml_out)
    return idx


def write_plist(bundle, out_path):
    region = "is" if bundle.startswith("IcelandicEnglish") else "en"
    copyright_ = COPYRIGHT_ENRICHED if bundle.endswith("ENRICHED") else COPYRIGHT_BASE
    content = PLIST_TEMPLATE.format(
        region=region, bundle_id=bundle, display_name=_display_name(bundle), copyright=copyright_,
    )
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--direction", choices=["is2en", "en2is"])
    parser.add_argument("--all", action="store_true", help="Build both directions (base only, unless --with-ino)")
    parser.add_argument("--with-ino", action="store_true",
                         help="EnglishIcelandic only: attach ÍNO definitions (CC BY-NC-ND 4.0). "
                              "LOCAL BUILD ONLY — never commit or redistribute this bundle.")
    parser.add_argument("--limit", type=int, help="Only build the first N headwords (fast dev iteration)")
    parser.add_argument("--fold", action="store_true",
                         help="Render morphology/definition/idiom blocks as collapsible <details> drawers "
                              "instead of the default always-visible <div>s (ancient-greek-dictionary style).")
    args = parser.parse_args()

    if not args.all and not args.direction:
        parser.error("Specify --direction, or use --all")
    if args.with_ino and args.direction == "is2en":
        parser.error("--with-ino only applies to en2is (ÍNO defines Icelandic words, not English)")

    fold = args.fold

    print("Loading glossary...")
    pairs = load_all_pairs(min_score=MIN_SCORE)
    print(f"Loaded {len(pairs)} pairs above score threshold {MIN_SCORE}")

    directions = {"is2en", "en2is"} if args.all else {args.direction}
    release_bundles = []
    local_bundles = []

    if "is2en" in directions:
        bundle = "IcelandicEnglish"
        print(f"Building {bundle} (BÍN + OEWN)...")
        xml_path = os.path.join(OUT_DIR, f"{bundle}.xml")
        count = build_is2en(pairs, xml_path, limit=args.limit, fold=fold)
        write_plist(bundle, os.path.join(OUT_DIR, f"{bundle}.plist"))
        print(f"  {bundle}: {count} entries")
        release_bundles.append(bundle)

    if "en2is" in directions:
        bundle = "EnglishIcelandic"
        print(f"Building {bundle} (BÍN only, base build)...")
        xml_path = os.path.join(OUT_DIR, f"{bundle}.xml")
        count = build_en2is(pairs, xml_path, with_ino=False, limit=args.limit, fold=fold)
        write_plist(bundle, os.path.join(OUT_DIR, f"{bundle}.plist"))
        print(f"  {bundle}: {count} entries")
        release_bundles.append(bundle)

        if args.with_ino:
            enriched_bundle = f"{bundle}ENRICHED"
            print(f"Building {enriched_bundle} (BÍN + ÍNO — LOCAL ONLY, DO NOT DISTRIBUTE)...")
            xml_path = os.path.join(OUT_DIR, f"{enriched_bundle}.xml")
            count = build_en2is(pairs, xml_path, with_ino=True, limit=args.limit, fold=fold)
            write_plist(enriched_bundle, os.path.join(OUT_DIR, f"{enriched_bundle}.plist"))
            print(f"  {enriched_bundle}: {count} entries (ÍNO, CC BY-NC-ND 4.0 — local build only)")
            local_bundles.append(enriched_bundle)

    os.makedirs(OUT_DIR, exist_ok=True)
    _merge_bundle_list(os.path.join(OUT_DIR, "bundles.txt"), release_bundles)
    _merge_bundle_list(os.path.join(OUT_DIR, "local_bundles.txt"), local_bundles)

    print(f"Done. {len(release_bundles)} redistributable bundle(s), {len(local_bundles)} local-only bundle(s).")
    if local_bundles:
        print("Reminder: local-only bundles must never be committed, released, or shared. See LICENSE.")


if __name__ == "__main__":
    main()
