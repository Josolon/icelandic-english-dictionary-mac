#
# Builds bundles listed in src/generated/bundles.txt (and, for `install-local`
# only, src/generated/local_bundles.txt) with Apple's DictionaryDevelopmentKit.
#
# Run `python scripts/build_dict.py --all [--with-ino]` first to populate
# src/generated/.
#
# bundles.txt      -> redistributable bundles (IcelandicEnglish, EnglishIcelandic)
# local_bundles.txt -> ÍNO-enriched bundles (CC BY-NC-ND 4.0). `install` never
#                       touches this file — only `install-local` does. Never
#                       add these to a release.
#

.PHONY: all install install-local clean _build_from _install_from

DICT_DEV_KIT_OBJ_DIR = /Applications/XcodeAdditionalTools/Utilities/DictionaryDevelopmentKit
DICT_BUILD_TOOL_DIR  = $(DICT_DEV_KIT_OBJ_DIR)/bin
BUILD_DICT_XML        = $(DICT_BUILD_TOOL_DIR)/build_dict.sh

MIN_OS_VERSION   = 10.6
export MACOSX_DEPLOYMENT_TARGET=$(MIN_OS_VERSION)

GEN_DIR      = src/generated
OBJECTS_DIR  = src/objects
CSS_PATH     = src/shared/Dictionary.css
INSTALL_DIR  = $(HOME)/Library/Dictionaries

# Internal helper targets, invoked via recursive $(MAKE) with LIST= set —
# NOT via a macro embedded in another recipe's shell block, which breaks
# once the macro's newlines land inside an already backslash-continued line.

# build_dict.sh wipes its objects/ directory on every invocation, so each
# bundle must be built AND copied out before moving on to the next one.
_build_from:
	@mkdir -p $(OBJECTS_DIR) built
	@while read -r NAME; do \
		[ -z "$$NAME" ] && continue; \
		echo "Building $$NAME..."; \
		(cd $(OBJECTS_DIR) && "$(BUILD_DICT_XML)" "$$NAME" "../generated/$$NAME.xml" "../shared/Dictionary.css" "../generated/$$NAME.plist"); \
		rm -rf "built/$$NAME.dictionary"; \
		cp -R "$(OBJECTS_DIR)/objects/$$NAME.dictionary" "built/"; \
	done < "$(LIST)"

_install_from:
	@mkdir -p "$(INSTALL_DIR)"
	@while read -r NAME; do \
		[ -z "$$NAME" ] && continue; \
		echo "Installing $$NAME.dictionary..."; \
		rm -rf "$(INSTALL_DIR)/$$NAME.dictionary"; \
		cp -R "built/$$NAME.dictionary" "$(INSTALL_DIR)/"; \
	done < "$(LIST)"

all:
	@if [ ! -f "$(GEN_DIR)/bundles.txt" ]; then \
		echo "No bundles found. Run: python scripts/build_dict.py --all"; exit 1; \
	fi
	@$(MAKE) --no-print-directory _build_from LIST="$(GEN_DIR)/bundles.txt"

install: all
	@$(MAKE) --no-print-directory _install_from LIST="$(GEN_DIR)/bundles.txt"
	@echo "Installed. Open Dictionary.app Settings and enable the ones you want."

# Also builds/installs ÍNO-enriched bundles (CC BY-NC-ND 4.0). Local use only —
# do not use this target's output to produce anything you plan to share.
install-local: install
	@if [ -f "$(GEN_DIR)/local_bundles.txt" ] && [ -s "$(GEN_DIR)/local_bundles.txt" ]; then \
		echo "Building local-only (ÍNO-enriched) bundles — do not redistribute these..."; \
		$(MAKE) --no-print-directory _build_from LIST="$(GEN_DIR)/local_bundles.txt"; \
		$(MAKE) --no-print-directory _install_from LIST="$(GEN_DIR)/local_bundles.txt"; \
	fi
	@echo "Installed. Open Dictionary.app Settings and enable the ones you want."

clean:
	$(RM) -rf $(OBJECTS_DIR) $(GEN_DIR) built
