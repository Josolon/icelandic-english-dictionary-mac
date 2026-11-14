# Icelandic-English Dictionary Builder

Compiles the CLARIN **English-Icelandic/Icelandic-English glossary 21.09**
into local dictionary bundles, so lookup works system-wide — in both
directions.

It builds two forms from the same generated XML:

* **macOS** — `.dictionary` plugins for the native Dictionary app and the
  system-wide "Look Up" feature.
* **Linux & Windows** — a StarDict build for
  [GoldenDict-ng](https://xiaoyifang.github.io/goldendict-ng/), whose
  **Scan Popup** gives the same select-a-word-and-look-it-up workflow. See
  [docs/GOLDENDICT.md](docs/GOLDENDICT.md).

**v1.3.1** — Dark mode for the macOS `.dictionary` bundles. The stylesheet had no dark-mode rules, so the greys tuned for white fell to poor contrast on Dictionary.app's dark page, and the greys the generator emits inline outranked the stylesheet. Both are now themed (the GoldenDict build already was). The dictionary data is unchanged.

**v1.3.0** — Linux and Windows support via StarDict/GoldenDict-ng, from the
same XML as the macOS bundles: every entry and every BÍN-indexed inflected
form, so `hestinum` resolves to `hestur` exactly as it does on macOS. The
`bundles.txt` / `local_bundles.txt` split is honoured on that path too, so the
ÍNO-enriched bundle stays out of the release. The project also dropped its
`-mac` suffix, which stopped being accurate with this release; GitHub redirects
the old URLs.

## What gets built

| Bundle | Direction | Sources | Redistributable? |
|---|---|---|---|
| `IcelandicEnglish` | IS headword → EN translations | glossary + institutions/cities + BÍN (Icelandic inflection) + Open English WordNet (English definitions) + idioms + geo notes | **Yes** — CC BY-SA 4.0 |
| `EnglishIcelandic` | EN headword → IS translations | glossary + institutions/cities + BÍN + idioms + geo notes | **Yes** — CC BY-SA 4.0 |
| `EnglishIcelandicENRICHED` | EN headword → IS translations, with Icelandic-language definitions | everything in `EnglishIcelandic` + **ÍNO** | **No — local build only, do not share** |

Morphology tables, OEWN/ÍNO definitions, and idiom blocks are rendered as
always-visible `<div>`s rather than click-to-expand drawers — matching the
companion [ancient-greek-dictionary](../ancient-greek-dictionary) project's style
("Declensions and principal parts always visible (no folds)"). Pass
`--fold` to `build_dict.py` if you want the older collapsible `<details>`
presentation instead.

Beyond the core glossary, three more CC BY 4.0 CLARIN datasets are folded
in as supplementary content:
- **Idiomatic Expressions 22.09** (1,000 IS↔EN idioms derived from ISLEX,
  with literal meanings and example sentences) — shown as an "Orðasambönd"
  drawer under any headword/candidate that matches one of the idiom's
  lemmatized keywords, in both directions.
- **Translations of institutions, companies and titles 22.01** (2,480
  IS↔EN official name pairs) and **cities_is2en** (192 IS→EN city name
  pairs) — merged directly into the translation-pair pool used by both
  directions, so official institution/company/title names and city names
  show up as headwords and candidates alongside the glossary's own pairs.
- **countries_is2iso** + **isprep4cc** + **isprep4isloc** — attached as a
  short "geo note" (ISO 3166-1 code and/or the idiomatic Icelandic
  preposition used with that place) under matching Icelandic country/place
  names. Matching is case-sensitive on purpose: Icelandic place names are
  often capitalized common nouns (e.g. the farm "Hestur" vs. the word
  "hestur", horse), so case-insensitive matching would misattach geo notes
  to ordinary vocabulary.

Every Icelandic word (headword in the IS→EN bundle, translation candidate
in the EN→IS bundles) gets a full BÍN inflection table and indexed
inflected forms, so looking up e.g. "hestinum" resolves to "hestur" — same
mechanism as the companion `icelandic-dictionary` and
`icelandic-nordic-dictionary` projects.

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
  [icelandic-dictionary](../icelandic-dictionary) for why this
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

4. **Idiomatic Expressions 22.09 (CC BY 4.0, optional but recommended)**:
   download from
   https://repository.clarin.is/repository/xmlui/handle/20.500.12537/275
   and unzip `Idiomatic_expressions.tsv` into `data/idioms/`.

5. **Translations of institutions, companies and titles 22.01 (CC BY 4.0,
   optional but recommended)**: download the CSV from
   https://repository.clarin.is/repository/xmlui/handle/20.500.12537/184
   into `data/institutions.csv` (note: the file is ISO-8859-1 encoded, not
   UTF-8 — `extra_sources.py` handles that itself, just don't re-save it).

6. **cities_is2en, countries_is2iso, isprep4cc, isprep4isloc (all CC BY
   4.0, optional but recommended)**: download the JSON files from
   https://repository.clarin.is/repository/xmlui/handle/20.500.12537/66 ,
   /61 , /60 , and /58 respectively, into `data/cities_is2en.json`,
   `data/countries_is2iso.json`, `data/isprep4cc.json`, and
   `data/isprep4isloc.json`.

All six of these are optional in the sense that `build_dict.py` degrades
gracefully (skips the corresponding annotation/pairs) if a file is
missing — but the glossary, OEWN, and the four small CC BY 4.0 files in
steps 4-6 are what make the redistributable bundles worth having; only
ÍNO (step 3) carries the ND restriction.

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

# Collapsible <details> drawers instead of the default always-visible blocks:
python scripts/build_dict.py --all --fold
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

## Linux and Windows (GoldenDict-ng)

The same generated XML also builds as **StarDict**, which
[GoldenDict-ng](https://xiaoyifang.github.io/goldendict-ng/) reads on Linux,
Windows and macOS — every entry and every BÍN-indexed inflected form.
GoldenDict's **Scan Popup** is the direct analogue of macOS Look Up: select a
word anywhere on screen and get the entry.

```bash
./scripts/package_goldendict.sh v1.3.1
```

This mirrors the Makefile's split for the same licensing reason: `bundles.txt`
goes to `dist/goldendict/` and is zipped for release, `local_bundles.txt` goes
to `dist/goldendict-local/` and never is. The build needs nothing but Python 3 —
no Dictionary Development Kit and no macOS.

See **[docs/GOLDENDICT.md](docs/GOLDENDICT.md)** for the full setup — adding the
folder, installing the stylesheet (StarDict has no stylesheet slot, so it ships
separately), enabling Scan Popup, and the Wayland caveat.

## Project Structure

- `scripts/parse_glossary.py`: parses the glossary TSV, groups by headword
  in each direction, ranks candidates by the source's own confidence score.
- `scripts/bin_morphology.py`: BÍN-powered inflection table renderer
  (shared with the companion projects).
- `scripts/oewn_lookup.py`: looks up English definitions in the Open
  English WordNet JSON release.
- `scripts/ino_lookup.py`: looks up Icelandic definitions in ÍNO. Only
  imported by the `--with-ino` build path.
- `scripts/extra_sources.py`: loads the idioms/institutions/cities/
  countries/prepositions datasets — institutions and cities become extra
  translation pairs merged into the same pool the glossary produces;
  idioms and geo notes are annotations attached at render time.
- `scripts/build_dict.py`: generates the Apple Dictionary XML + plist for
  each bundle.
- `scripts/install_dictionary.sh`: one-command build + install.
- `scripts/build_stardict.py`: Apple XML → StarDict, for GoldenDict on
  Linux/Windows.
- `scripts/verify_stardict.py`: independent reader that checks a built
  StarDict set (sort order, offsets, UTF-8, inflected-form lookup).
- `scripts/dictzip.py`: random-access gzip for the StarDict body.
- `scripts/package_goldendict.sh`: one-command GoldenDict build, honouring the
  same `bundles.txt` / `local_bundles.txt` split as the Makefile.
- `src/shared/GoldenDictArticle.css`: stylesheet for the GoldenDict build.
- `docs/GOLDENDICT.md`: Linux/Windows install guide.
- `data/`: source data you download yourself (gitignored).
- `src/generated/bundles.txt`: redistributable bundles for `make install`.
- `src/generated/local_bundles.txt`: ÍNO-enriched bundles for
  `make install-local` — never mixed into `bundles.txt`, never released.

## Release Assets Policy

- `IcelandicEnglish.dictionary` and `EnglishIcelandic.dictionary` (base
  build) may be published in GitHub Releases with attribution, per
  CC BY-SA 4.0 (share-alike, inherited from BÍN — label releases
  accordingly, not as plain CC BY 4.0).
- **`EnglishIcelandicENRICHED.dictionary` must never be uploaded anywhere.**
  If you're not sure whether a bundle you're about to share was built with
  `--with-ino`, rebuild it without the flag first.
- The same applies to the StarDict builds. `dist/goldendict/` is the
  redistributable set and is what gets zipped; `dist/goldendict-local/` holds
  the ÍNO-enriched StarDict set and is never zipped and never released. A
  StarDict conversion is a derivative in exactly the way the ND clause means.

## Attribution

- Glossary 21.09, Idiomatic Expressions 22.09, and Translations of
  institutions, companies and titles 22.01: Árni Magnússon Institute for
  Icelandic Studies, via CLARIN Iceland.
- cities_is2en, countries_is2iso, isprep4cc, isprep4isloc: Miðeind ehf. /
  Árni Magnússon Institute for Icelandic Studies, via CLARIN Iceland.
- Morphology: BÍN, **CC BY-SA 4.0** — this is why the redistributable
  bundles are CC BY-SA 4.0 rather than CC BY 4.0. Accessed via the
  `islenska` package, Miðeind ehf. BÍN requires this credit verbatim
  (do not edit, paraphrase, translate, abbreviate, or reflow it):

      Beygingarlýsing íslensks nútímamáls. Stofnun Árna Magnússonar í íslenskum fræðum.
      Höfundur og ritstjóri Kristín Bjarnadóttir.
- English definitions: Open English WordNet (Global WordNet Association).
- Icelandic definitions (`--with-ino` builds): ÍNO, Árni Magnússon
  Institute for Icelandic Studies, via CLARIN Iceland.

See CREDITS.md for full citations and LICENSE for the complete,
per-bundle licensing breakdown.
