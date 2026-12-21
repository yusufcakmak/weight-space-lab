PYTHON ?= python3.12
PY := .venv/bin/python
.PHONY: setup verify
setup:
	@$(PYTHON) -c 'import sys; (3,10) <= sys.version_info[:2] <= (3,12) or sys.exit("Use Python 3.10 to 3.12 for NumPy 1.26.4")'
	@test -x $(PY) || $(PYTHON) -m venv .venv
	$(PY) -m pip install --disable-pip-version-check numpy==1.26.4

verify:
	$(PY) -B -m unittest discover -s tests
	$(PY) -B build.py --check
	$(PY) -B studies/scope-audit/test_recount.py
	@set -e; for path in studies/*/recount.py; do \
	    echo "Recounting $$path"; $(PY) -B "$$path"; \
	done
