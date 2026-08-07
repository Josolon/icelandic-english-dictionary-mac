# Credits

This project combines local build tooling with several external language
resources. See LICENSE for which build outputs each source's terms allow
you to redistribute.

## Glossary (core bilingual data)

English-Icelandic/Icelandic-English glossary 21.09.
Compiled by Steinþór Steingrímsson, Luke James Obrien, Finnur Ágúst
Ingimundarson, Árni Davíð Magnússon, Þórdís Dröfn Andrésdóttir, and Inga
Guðrún Eiríksdóttir — The Árni Magnússon Institute for Icelandic Studies /
Reykjavik University, via CLARIN Iceland.
License: CC BY 4.0.
https://repository.clarin.is/repository/xmlui/handle/20.500.12537/144

## Idioms, Official Names, and Geo Annotations

- **Idiomatic Expressions 22.09** — 1,000 IS↔EN idioms processed from
  ISLEX. Authors: Björn Halldórsson, Árni Davíð Magnússon, Finnur Ágúst
  Ingimundarson, Einar Freyr Sigurðsson, Steinþór Steingrímsson, Halldóra
  Jónsdóttir, Þórdís Úlfarsdóttir — The Árni Magnússon Institute for
  Icelandic Studies, via CLARIN Iceland. License: CC BY 4.0.
  https://repository.clarin.is/repository/xmlui/handle/20.500.12537/275
- **Translations of institutions, companies and titles 22.01** — Author:
  Árni Davíð Magnússon — The Árni Magnússon Institute for Icelandic
  Studies, via CLARIN Iceland. License: CC BY 4.0.
  https://repository.clarin.is/repository/xmlui/handle/20.500.12537/184
- **cities_is2en**, **countries_is2iso**, **isprep4cc**, **isprep4isloc**
  — Miðeind ehf. / Árni Magnússon Institute for Icelandic Studies, via
  CLARIN Iceland. License: CC BY 4.0.
  https://repository.clarin.is/repository/xmlui/handle/20.500.12537/66 ,
  /61 , /60 , /58

## Morphology and Lookup Runtime

Inflection tables and inflected-form lookup are derived from BÍN
(Beygingarlýsing íslensks nútímamáls / Database of Icelandic Morphology),
https://bin.arnastofnun.is/. The copyright holder is Stofnun Árna
Magnússonar í íslenskum fræðum.

In accordance with the BÍN license terms, credit is hereby given as follows.
**DO NOT EDIT, PARAPHRASE, TRANSLATE, ABBREVIATE, OR REFLOW the indented
line below** — BÍN's terms require this exact wording:

    Beygingarlýsing íslensks nútímamáls. Stofnun Árna Magnússonar í íslenskum fræðum.
    Höfundur og ritstjóri Kristín Bjarnadóttir.

This credit line must be reproduced verbatim by anyone redistributing these
bundles or any derivative of them. It is also carried in each bundle's own
`DCSDictionaryCopyright` metadata, so it reaches users who never see this
file.

License: **CC BY-SA 4.0** — this is BÍN's own license, not something
inherited from the access package below. It is a share-alike license, and
BÍN-derived inflection tables are embedded in every bundle — so the
combined bundles must themselves be distributed under CC BY-SA 4.0. See
LICENSE. (BÍN terms: https://bin.arnastofnun.is/gogn/skilmalar/ and
https://bin.arnastofnun.is/DMII/LTdata/conditions/)

Accessed here via the `islenska` (BinPackage) Python package, Copyright ©
Miðeind ehf., original author Vilhjálmur Þorsteinsson, which embeds the BÍN
vocabulary; the package code is MIT, but the BÍN data it carries remains
CC BY-SA 4.0. Neither Miðeind ehf. nor this project claims any endorsement,
sponsorship, or official status granted by the BÍN copyright holder.

If you additionally want a dated retrieval citation for academic use, BÍN's
prescribed form is *Beygingarlýsing íslensks nútímamáls. (E.d.) Kristín
Bjarnadóttir, ritstjóri. Stofnun Árna Magnússonar í íslenskum fræðum. Sótt
<date> á bin.arnastofnun.is.* — that is a citation convenience, and it does
not substitute for the required credit line above.

## English Definitions

Open English WordNet, a fork of Princeton WordNet developed by the Global
WordNet Association.
License: CC BY 4.0 (attribution to both Princeton WordNet and the Open
English WordNet team required).
https://github.com/globalwordnet/english-wordnet

## Icelandic Definitions (English→Icelandic, `--with-ino` builds only)

Íslensk nútímamálsorðabók (ÍNO) / A Dictionary of Contemporary Icelandic,
2026-02 release. Edited by Halldóra Jónsdóttir and Þórdís Úlfarsdóttir —
The Árni Magnússon Institute for Icelandic Studies, via CLARIN Iceland.
License: **CC BY-NC-ND 4.0 — see LICENSE for redistribution restrictions.
Builds using this source must stay local; do not publish them.**
https://repository.clarin.is/repository/xmlui/handle/20.500.12537/375

## Tooling and Packaging

Dictionary conversion/build scripts and packaging in this repository:
Jónatan Sólon and contributors. Portions (BÍN morphology rendering, Apple
Dictionary build pipeline structure) adapted from the companion
`icelandic-dictionary-mac` and `icelandic-nordic-dictionary-mac` projects.

## License Reminder

Always keep this CREDITS.md and the per-source attribution intact when
sharing anything derived from this repository. Verify current upstream
terms before assuming this file is still accurate — licenses can change
between dataset releases (see LICENSE for a documented example of that
happening with a companion project's ISLEX source).
