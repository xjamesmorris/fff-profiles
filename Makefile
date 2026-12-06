# Convenience targets for the fff-profiles tooling. See scripts/extract.py.
PYTHON ?= python3
BUNDLE ?= ../PrusaSlicer_config_bundle.ini
MANIFEST ?= manifest.json

.PHONY: help test test-net validate validate-net check hooks table list publish

help:
	@echo "Targets:"
	@echo "  make test      - run the offline test suite"
	@echo "  make test-net  - also run the pristine-Prusa-bundle smoke test (needs network)"
	@echo "  make validate  - check profiles, docs and repo hygiene"
	@echo "  make validate-net - also verify parent presets against Prusa's system bundle"
	@echo "  make check     - validate + test (what the pre-commit hook runs)"
	@echo "  make hooks     - enable the pre-commit hook in this clone"
	@echo "  make table     - regenerate the profile table in README.md"
	@echo "  make list      - list presets in an exported config bundle (BUNDLE=...)"
	@echo "  (disabled) make publish - would overwrite repo profiles"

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

table:
	$(PYTHON) scripts/profile_table.py

list:
	$(PYTHON) scripts/extract.py --source "$(BUNDLE)" --list

# Disabled 2026-12-05 at the author's request: it regenerates profiles/ from a master
# bundle, overwriting repo edits and restoring removed profiles. extract.py now refuses to
# overwrite, but the target stays disabled: the repo is the source of truth; extract single
# profiles with scripts/extract.py --filament instead.
publish:
	@echo "make publish is disabled (the repo is the source of truth). Use scripts/extract.py --filament for single profiles." >&2
	@exit 1
