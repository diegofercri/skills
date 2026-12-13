# Repository instructions

Read preferences/COMMON.md for the user's shared working preferences.

The canonical catalog is skills/, declared in catalog.json together with the phases, packs and roles of the phase agents. Agent prompts are composed from agents/ by `manage.py agents`. Keep cross-skill references relative and install the catalog together. manage.py must remain Python 3.10+ standard-library-only. Validate with `python manage.py validate` and `python -m unittest discover -s tests -v`.

Do not install globally during development/testing. Use an isolated `--home` directory, and a scratch `--project` for agents. Archived originals are historical data, not active instructions. Preserve their ZIP and checksums.
