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

## Morphology and Lookup Runtime

BÍN (Beygingarlýsing íslensks nútímamáls) access via the `islenska` Python
package. Package/provider: Miðeind ehf.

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
