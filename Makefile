PY ?= python3
VENV ?= .venv
SITE_DIR ?= site
PORT ?= 8000

.PHONY: install serve build clean sync

install:
	$(PY) -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -r requirements.txt

serve:
	$(VENV)/bin/mkdocs serve --dev-addr 127.0.0.1:$(PORT) --strict

build:
	$(VENV)/bin/mkdocs build --strict --site-dir $(SITE_DIR)

sync:
	$(PY) scripts/sync-contract.py

clean:
	rm -rf $(SITE_DIR) .cache
