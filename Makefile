# Convenience targets for the fff-profiles tooling. See scripts/extract.py.
PYTHON ?= python3
BUNDLE ?= ../PrusaSlicer_config_bundle.ini
MANIFEST ?= manifest.json

.PHONY: help test test-net validate validate-net check hooks status pull list publish

help:
	@echo "Targets:"
	@echo "  make test      - run the offline test suite"
	@echo "  make test-net  - also run the pristine-Prusa-bundle smoke test (needs network)"
	@echo "  make validate  - check profiles, docs and repo hygiene"
	@echo "  make validate-net - also verify parent presets against Prusa's system bundle"
	@echo "  make check     - validate + test (what the pre-commit hook runs)"
	@echo "  make hooks     - enable the pre-commit hook in this clone"
	@echo "  make status    - show repo profiles that differ from PrusaSlicer's presets"
	@echo "  make pull      - copy PrusaSlicer edits back into the repo profiles"
	@echo "  (legacy) make list   - list presets in a master bundle"
	@echo "  (disabled) make publish - would overwrite repo profiles; use scripts/sync.py"

test:
	$(PYTHON) -m unittest discover -s tests -v

test-net:
	FFF_NET_TESTS=1 $(PYTHON) -m unittest discover -s tests -v

validate:
	$(PYTHON) scripts/validate.py

validate-net:
	$(PYTHON) scripts/validate.py --check-system-presets

check: validate test

hooks:
	git config core.hooksPath .githooks
	@echo "pre-commit hook enabled (.githooks/pre-commit)"

status:
	$(PYTHON) scripts/sync.py status

pull:
	$(PYTHON) scripts/sync.py pull

list:
	$(PYTHON) scripts/extract.py --source "$(BUNDLE)" --list

# Disabled 2026-12-05 at the author's request: it regenerates profiles/ from a master
# bundle and would overwrite repo edits or restore removed profiles. The repo is the
# source of truth; use scripts/sync.py (status/pull/add). extract.py itself is unchanged.
publish:
	@echo "make publish is disabled: it would overwrite repo profiles. Use scripts/sync.py (status, pull, add)." >&2
	@exit 1
