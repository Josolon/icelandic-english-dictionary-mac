# macOS Icelandic-English Dictionary Builder

Compiles the CLARIN **English-Icelandic/Icelandic-English glossary 21.09**
into local Apple Dictionary bundles, so lookup works system-wide via macOS
"Look Up" — in both directions.

## What gets built

| Bundle | Direction | Sources | Redistributable? |
|---|---|---|---|
| `IcelandicEnglish` | IS headword → EN translations | glossary + BÍN (Icelandic inflection) + Open English WordNet (English definitions) | **Yes** — CC BY 4.0 |
| `EnglishIcelandic` | EN headword → IS translations | glossary + BÍN | **Yes** — CC BY 4.0 |
| `EnglishIcelandicENRICHED` | EN headword → IS translations, with Icelandic-language definitions | glossary + BÍN + **ÍNO** | **No — local build only, do not share** |

Every Icelandic word (headword in the IS→EN bundle, translation candidate
in the EN→IS bundles) gets a full BÍN inflection table and indexed
inflected forms, so looking up e.g. "hestinum" resolves to "hestur" — same
mechanism as the companion `icelandic-dictionary-mac` and
`icelandic-nordic-dictionary-mac` projects.

Where the two directions differ is how the *non-headword* side gets
defined, not just translated:
- **IS→EN**: each English candidate translation is annotated with its
  Open English WordNet gloss (and an example, if OEWN has one) — so you
  see what the English word actually means, not just its spelling.
- **EN→IS**: the base build only shows the Icelandic translation(s), since
  ISLEX/BÍN don't carry Icelandic-language glosses. Building with
  `--with-ino` attaches an actual Icelandic definition to each Icelandic
  candidate, sourced from Íslensk nútímamálsorðabók (ÍNO) — but ÍNO is
  CC BY-NC-ND 4.0, so **that build is for your own local use only and must
  never be redistributed.** See LICENSE for the full explanation and
  [icelandic-dictionary-mac](../icelandic-dictionary-mac) for why this
  project treats ND-licensed data the same way.

Where a glossary headword has multiple candidate translations, they're
ranked by the glossary's own per-direction confidence score (columns 12/13
of the source TSV) rather than shown in arbitrary order.

## Prerequisites

1. macOS with Xcode Additional Tools installed.
2. DictionaryDevelopmentKit available at:
   `/Applications/XcodeAdditionalTools/Utilities/DictionaryDevelopmentKit`
   (rename `/Applications/Additional Tools for Xcode` if needed — no spaces
   in the path).
3. Python virtual environment with the `islenska` package.

## Setup — download the source data

None of this is committed to the repo (see `.gitignore` and LICENSE for
why). Download it yourself:

1. **Glossary (CC BY 4.0, required)**: download `EN_IS_glossary.zip` from
   https://repository.clarin.is/repository/xmlui/handle/20.500.12537/144
   and unzip `IS-EN_glossary.tsv` into `data/`.

2. **Open English WordNet (CC BY 4.0, required for IS→EN definitions)**:
   download the JSON release from
   https://github.com/globalwordnet/english-wordnet/releases
   (`english-wordnet-<edition>-json.zip`) and unzip its contents into
   `data/oewn/`.

3. **ÍNO (CC BY-NC-ND 4.0, optional — only if you want `--with-ino`)**:
   download from
   https://repository.clarin.is/repository/xmlui/handle/20.500.12537/375
   and unzip the XML into `data/ino_data.xml`.
   **Personal, non-commercial use only. Do not redistribute anything built
   from this file** — see LICENSE.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install islenska
```

## Build

```bash
source .venv/bin/activate

# Both redistributable bundles:
python scripts/build_dict.py --all

# Single direction:
python scripts/build_dict.py --direction is2en
python scripts/build_dict.py --direction en2is

# Also build the local-only ÍNO-enriched EnglishIcelandic bundle:
python scripts/build_dict.py --all --with-ino

# Fast dev iteration (first N headwords only):
python scripts/build_dict.py --direction is2en --limit 500
```

## Install into Dictionary.app

Beginner one-command path:

```bash
./scripts/install_dictionary.sh              # base bundles only
./scripts/install_dictionary.sh --with-ino   # + local ÍNO-enriched bundle
```

Manual path:

```bash
make install         # IcelandicEnglish + EnglishIcelandic only
make install-local   # + EnglishIcelandicENRICHED, if it was built
```

Then open Dictionary.app → Settings, enable the dictionaries you want, and
restart Dictionary.app if it was already open.

## Project Structure

- `scripts/parse_glossary.py`: parses the glossary TSV, groups by headword
  in each direction, ranks candidates by the source's own confidence score.
- `scripts/bin_morphology.py`: BÍN-powered inflection table renderer
  (shared with the companion projects).
- `scripts/oewn_lookup.py`: looks up English definitions in the Open
  English WordNet JSON release.
- `scripts/ino_lookup.py`: looks up Icelandic definitions in ÍNO. Only
  imported by the `--with-ino` build path.
- `scripts/build_dict.py`: generates the Apple Dictionary XML + plist for
  each bundle.
- `scripts/install_dictionary.sh`: one-command build + install.
- `data/`: source data you download yourself (gitignored).
- `src/generated/bundles.txt`: redistributable bundles for `make install`.
- `src/generated/local_bundles.txt`: ÍNO-enriched bundles for
  `make install-local` — never mixed into `bundles.txt`, never released.

## Release Assets Policy

- `IcelandicEnglish.dictionary` and `EnglishIcelandic.dictionary` (base
  build) may be published in GitHub Releases with attribution, per CC BY 4.0.
- **`EnglishIcelandicENRICHED.dictionary` must never be uploaded anywhere.**
  If you're not sure whether a bundle you're about to share was built with
  `--with-ino`, rebuild it without the flag first.

## Attribution

- Glossary 21.09: Árni Magnússon Institute for Icelandic Studies, via
  CLARIN Iceland.
- Morphology: BÍN via the `islenska` package, Miðeind ehf.
- English definitions: Open English WordNet (Global WordNet Association).
- Icelandic definitions (`--with-ino` builds): ÍNO, Árni Magnússon
  Institute for Icelandic Studies, via CLARIN Iceland.

See CREDITS.md for full citations and LICENSE for the complete,
per-bundle licensing breakdown.
