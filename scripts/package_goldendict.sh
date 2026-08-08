#!/usr/bin/env bash
# Build the GoldenDict (Linux/Windows/macOS) bundles from the generated Apple
# Dictionary source XML.
#
# Prerequisite: src/generated/*.xml already built by
#   python scripts/build_dict.py --all [--with-ino]
#
# Mirrors the Makefile's split, and for the same licensing reason:
#
#   bundles.txt       -> dist/goldendict/       redistributable, zipped
#   local_bundles.txt -> dist/goldendict-local/ ÍNO-enriched, CC BY-NC-ND 4.0,
#                                               never zipped, never released
#
# The ND clause forbids distributing converted versions, and a StarDict set is a
# conversion just as much as a .dictionary bundle is.
#
# The .dict is dictzip-compressed by scripts/dictzip.py - no external binary
# needed, so this produces the same artifact on any machine with Python.
set -euo pipefail

cd "$(dirname "$0")/.."

GEN=src/generated
VERSION="${1:-dev}"

bookname_for() {
    case "$1" in
        IcelandicEnglish)         echo "Íslensk-ensk orðabók (Ís-en)" ;;
        EnglishIcelandic)         echo "Ensk-íslensk orðabók (En-ís)" ;;
        EnglishIcelandicENRICHED) echo "Ensk-íslensk orðabók, ÍNO-enriched (En-ís+)" ;;
        *)                        echo "$1" ;;
    esac
}

description_for() {
    case "$1" in
        *ENRICHED) echo "ISLEX Icelandic-English glossary with BÍN morphology, OEWN definitions and Íslensk nútímamálsorðabók enrichment. Local use only - the ÍNO data is CC BY-NC-ND 4.0." ;;
        *)         echo "CLARIN Icelandic-English glossary with BÍN morphology and Open English WordNet definitions. Glossary and BÍN: CC BY-SA 4.0." ;;
    esac
}

build_list() {
    local list="$1" out="$2"
    [ -f "$list" ] && [ -s "$list" ] || return 0

    rm -rf "$out"
    mkdir -p "$out"

    # Python does the traversal rather than a shell loop over $(cat) - zsh does
    # not word-split unquoted variables, so a newline-separated list would come
    # through as a single argument.
    while IFS= read -r name; do
        [ -z "$name" ] && continue
        python3 scripts/build_stardict.py "$GEN/$name.xml" \
            --out "$out" \
            --name "$name" \
            --bookname "$(bookname_for "$name")" \
            --website "https://github.com/Josolon/icelandic-english-dictionary" \
            --description "$(description_for "$name")"
        python3 scripts/verify_stardict.py "$out/$name"
    done < "$list"

    cp src/shared/GoldenDictArticle.css "$out/article-style.css"
    cp docs/GOLDENDICT.md "$out/README.md"
    cp LICENSE "$out/LICENSE"
    cp CREDITS.md "$out/CREDITS.md"
}

if [ ! -f "$GEN/bundles.txt" ]; then
    echo "No bundles found. Run: python scripts/build_dict.py --all" >&2
    exit 1
fi

build_list "$GEN/bundles.txt" dist/goldendict
build_list "$GEN/local_bundles.txt" dist/goldendict-local

ZIP="dist/IcelandicEnglish-GoldenDict-${VERSION}.zip"
rm -f "$ZIP"
(cd dist && zip -r -q "$(basename "$ZIP")" goldendict)

echo
echo "Built $ZIP"
ls -lh "$ZIP"

if [ -d dist/goldendict-local ]; then
    echo
    echo "Also built dist/goldendict-local (ÍNO-enriched) - point your own"
    echo "GoldenDict at it, but do not publish it: the ÍNO data is ND-licensed."
    du -sh dist/goldendict-local
fi
