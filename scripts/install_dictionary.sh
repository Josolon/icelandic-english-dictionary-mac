#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
VENV_DIR="${REPO_ROOT}/.venv"
PYTHON_BIN="${VENV_DIR}/bin/python"
DDK_BIN="/Applications/XcodeAdditionalTools/Utilities/DictionaryDevelopmentKit/bin/build_dict.sh"
DDK_BIN_SPACED="/Applications/Additional Tools for Xcode/Utilities/DictionaryDevelopmentKit/bin/build_dict.sh"

WITH_INO=0
if [[ "${1:-}" == "--with-ino" ]]; then
  WITH_INO=1
fi

echo "[1/5] Checking platform"
if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "This installer is for macOS only."
  exit 1
fi

echo "[2/5] Checking DictionaryDevelopmentKit"
if [[ ! -x "${DDK_BIN}" ]]; then
  echo "Missing DictionaryDevelopmentKit build tool: ${DDK_BIN}"
  if [[ -x "${DDK_BIN_SPACED}" ]]; then
    echo "Detected Xcode tools in a path with spaces."
    echo "Rename it so build tools use a space-free path:"
    echo "  sudo mv \"/Applications/Additional Tools for Xcode\" \"/Applications/XcodeAdditionalTools\""
  else
    echo "Install Xcode Additional Tools and try again."
  fi
  exit 1
fi

echo "[3/5] Checking source data"
if [[ ! -f "${REPO_ROOT}/data/IS-EN_glossary.tsv" ]]; then
  echo "Missing data/IS-EN_glossary.tsv (CC BY 4.0). Download EN_IS_glossary.zip from:"
  echo "  https://repository.clarin.is/repository/xmlui/handle/20.500.12537/144"
  echo "and unzip IS-EN_glossary.tsv into data/."
  exit 1
fi
if [[ ! -d "${REPO_ROOT}/data/oewn" ]]; then
  echo "Missing data/oewn/ (Open English WordNet, CC BY 4.0). Download the JSON release from:"
  echo "  https://github.com/globalwordnet/english-wordnet/releases"
  echo "and unzip it into data/oewn/."
  exit 1
fi
if [[ "${WITH_INO}" == "1" && ! -f "${REPO_ROOT}/data/ino_data.xml" ]]; then
  echo "Missing data/ino_data.xml (CC BY-NC-ND 4.0, personal non-commercial use only). Download it from:"
  echo "  https://repository.clarin.is/repository/xmlui/handle/20.500.12537/375"
  echo "and unzip the XML into data/ino_data.xml."
  exit 1
fi

# Optional CC BY 4.0 enrichment sources — build_dict.py degrades gracefully
# (skips the corresponding annotation/pairs) if any of these are missing,
# so we only warn, not fail.
if [[ ! -f "${REPO_ROOT}/data/idioms/Idiomatic_expressions.tsv" ]]; then
  echo "Note: data/idioms/Idiomatic_expressions.tsv not found — idioms will be skipped."
  echo "  Get it from https://repository.clarin.is/repository/xmlui/handle/20.500.12537/275"
fi
if [[ ! -f "${REPO_ROOT}/data/institutions.csv" ]]; then
  echo "Note: data/institutions.csv not found — institution/company/title pairs will be skipped."
  echo "  Get it from https://repository.clarin.is/repository/xmlui/handle/20.500.12537/184"
fi
if [[ ! -f "${REPO_ROOT}/data/cities_is2en.json" || ! -f "${REPO_ROOT}/data/countries_is2iso.json" \
   || ! -f "${REPO_ROOT}/data/isprep4cc.json" || ! -f "${REPO_ROOT}/data/isprep4isloc.json" ]]; then
  echo "Note: one or more of cities_is2en.json/countries_is2iso.json/isprep4cc.json/isprep4isloc.json"
  echo "  not found in data/ — the corresponding city pairs/geo notes will be skipped. Get them from"
  echo "  https://repository.clarin.is/repository/xmlui/handle/20.500.12537/66 , /61 , /60 , /58"
fi

echo "[4/5] Creating virtual environment (if needed) and installing islenska"
if [[ ! -x "${PYTHON_BIN}" ]]; then
  python3 -m venv "${VENV_DIR}"
fi
"${PYTHON_BIN}" -m pip install --quiet --upgrade pip
"${PYTHON_BIN}" -m pip install --quiet islenska

cd "${REPO_ROOT}"
if [[ "${WITH_INO}" == "1" ]]; then
  echo "[5/5] Building and installing IcelandicEnglish + EnglishIcelandic + ÍNO-enriched EnglishIcelandic"
  echo "      The ÍNO-enriched bundle is CC BY-NC-ND 4.0 — for your personal use only. Do not share it."
  "${PYTHON_BIN}" scripts/build_dict.py --all --with-ino
  make install-local
else
  echo "[5/5] Building and installing IcelandicEnglish + EnglishIcelandic (base, fully redistributable)"
  "${PYTHON_BIN}" scripts/build_dict.py --all
  make install
fi

echo "Done. Open Dictionary.app Settings and enable the dictionaries you want."
