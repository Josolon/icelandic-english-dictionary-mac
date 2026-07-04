"""Look up Icelandic definitions in ÍNO (Íslensk nútímamálsorðabók).

CC BY-NC-ND 4.0 — see LICENSE. This module is only ever imported from the
`--with-ino` build path; its output must never be committed or redistributed.

Parser adapted from the companion `icelandic-dictionary-mac` project's
`parse_source_data()`, trimmed to definitions/examples only (paradigm
tables are handled by bin_morphology.py / BÍN in this project instead).
"""
import json
import os
import xml.etree.ElementTree as ET
from collections import defaultdict

INO_XML = "data/ino_data.xml"
INO_CACHE_JSON = "data/ino_index.cache.json"

_index = None


def _local(tag):
    return tag.split("}")[-1]


def _collect_texts(node):
    texts = []
    if node.text and node.text.strip():
        texts.append(node.text.strip())
    for child in node:
        texts.extend(_collect_texts(child))
    return texts


def _is_inside_idiom(node, parent_map):
    curr = node
    while curr in parent_map:
        curr = parent_map[curr]
        if _local(curr.tag) in ("SemanticIdiomaticity", "VerbPhrase", "Phrase"):
            return True
    return False


def _parse_entry(entry):
    headword = ""
    for sub in entry.iter():
        if _local(sub.tag) == "feat" and sub.attrib.get("att") in ("writtenForm", "lemma", "headword"):
            val = (sub.attrib.get("val") or sub.attrib.get("value") or "").strip()
            if val:
                headword = val
                break
    if not headword:
        return None

    parent_map = {c: p for p in entry.iter() for c in p}
    definitions, examples = [], []

    for child in entry.iter():
        tag = _local(child.tag)
        if tag in ("Definition", "SemanticDefinition", "merking", "skilgreining"):
            if _is_inside_idiom(child, parent_map):
                continue
            texts = _collect_texts(child)
            text_val = texts[0] if texts else ""
            for sub in child.iter():
                if _local(sub.tag) == "feat" and sub.attrib.get("att", "").lower() in (
                    "definition", "text", "gloss", "explanation", "merking", "skilgreining",
                ):
                    val = (sub.attrib.get("val") or sub.attrib.get("value") or "").strip()
                    if val:
                        text_val = val
            if text_val and text_val != headword and text_val not in definitions:
                definitions.append(text_val)
        elif tag in ("SenseExample", "ContextualUsage", "notkunardæmi"):
            if _is_inside_idiom(child, parent_map):
                continue
            texts = _collect_texts(child)
            ex_val = texts[0] if texts else ""
            if ex_val and ex_val != headword and ex_val not in examples:
                examples.append(ex_val)

    if not definitions:
        return None
    return headword, {"definitions": definitions, "examples": examples}


def _build_index():
    if not os.path.exists(INO_XML):
        raise FileNotFoundError(
            f"Missing {INO_XML}. Download it yourself (CC BY-NC-ND 4.0, "
            "personal non-commercial use only, do not redistribute) from "
            "https://repository.clarin.is/repository/xmlui/handle/20.500.12537/375 "
            "and unzip the XML into data/ino_data.xml."
        )
    print(f"Parsing ÍNO from {INO_XML} (this is slow, ~40MB XML)...")
    tree = ET.parse(INO_XML)
    root = tree.getroot()
    index = defaultdict(list)
    entries = [n for n in root.iter() if _local(n.tag) == "LexicalEntry"]
    for entry in entries:
        result = _parse_entry(entry)
        if result:
            headword, data = result
            index[headword.lower()].append(data)
    print(f"Indexed {len(index)} ÍNO headwords from {len(entries)} entries")
    return index


def lookup(lemma):
    """Return a list of {"definitions": [...], "examples": [...]} for `lemma`
    (case-insensitive), or [] if ÍNO has no entry."""
    global _index
    if _index is None:
        if os.path.exists(INO_CACHE_JSON):
            with open(INO_CACHE_JSON, encoding="utf-8") as f:
                _index = json.load(f)
        else:
            _index = _build_index()
            with open(INO_CACHE_JSON, "w", encoding="utf-8") as f:
                json.dump(_index, f, ensure_ascii=False)
    return _index.get(lemma.lower(), [])
