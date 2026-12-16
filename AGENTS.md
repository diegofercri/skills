# Repository instructions

Read preferences/COMMON.md for the user's shared working preferences.

The canonical catalog is skills/, declared in catalog.json together with the phases, packs, roles and workflow settings of the phase agents. `manage.py workflow` prints the It's a Plan workflow of a pack; the rules of its steps live in the pipeline skill. Keep cross-skill references relative and install the catalog together. manage.py must remain Python 3.10+ standard-library-only. Validate with `python manage.py validate` and `python -m unittest discover -s tests -v`.

Do not install globally during development/testing. Use an isolated `--home` directory. Archived originals are historical data, not active instructions. Preserve their ZIP and checksums.
