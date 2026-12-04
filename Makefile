PYTHON ?= python3

.PHONY: verify
verify:
	$(PYTHON) -m unittest discover -s tests -v
