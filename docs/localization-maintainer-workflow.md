# Localization maintainer workflow

English sources live in `dashboards/en/`. Generated German, French and Spanish dashboards live in `dashboards/de/`, `dashboards/fr/` and `dashboards/es/`. Edit English sources or translation catalogues, never generated dashboards.

Use the project `localize-dashboards` skill to coordinate extraction, English review, AI translation, generation and tests. It stops for explicit confirmation when the English review finds errors. English dashboard edits are never automatic.

## Commands

Run from the repository root (scripts also resolve the repository independently of the working directory):

```bash
python3 internal/l10n/l10n-extract-strings.py
# Review English; obtain confirmation if errors were found; translate pending catalogue entries.
python3 internal/l10n/l10n-translate-dashboards.py
python3 -m unittest discover -s internal/l10n -p 'test_*.py'
python3 internal/l10n/l10n-translate-dashboards.py --check
git diff --check
```

Catalogues live in `internal/l10n/labels/{en,de,fr,es}.json`. English entries have `source`, `revision` and `occurrences` (filename, JSON pointer and semantic identity). Target `messages` use the same IDs with `source_revision` and `translation`. Missing or stale translations remain pending until a valid translation for the current source revision exists. Unchanged translations are preserved. Removed target entries are ignored and may remain for history. Identical source strings share a translation.

Extraction reports new, changed and removed labels and pending IDs per language as JSON. Confidently matched edits keep IDs; ambiguous edits become removed/new. Protected loadpoint names in `internal/l10n/exclusions.json` (Stellplatz and Garage, including their Ø variants) are preserved. These names are installation-specific and must be customized by users for their own loadpoints.

Generation validates all requested languages before writing. Placeholders must remain identical. Only explicitly recognized display-text locations and dependent table-sort references are translated. Queries, aliases, matchers and data sources stay unchanged. Plugin-specific fields require explicit rules and regression tests; this is not a universal Grafana plugin translator.

Generated UIDs receive `-de`, `-fr` or `-es`; links to known English dashboard UIDs under local `/d/` and `/d-solo/` paths follow the same language. URL parameters and fragments stay intact, except that `dtab` is updated to the exact translated tab title (including legacy `tarifs` links). Dashboard tags and tag-based dropdown filters receive matching language suffixes so menus stay within their language. External links and links to dashboards outside this source set stay unchanged. English and translated dashboards can coexist.

Use `--languages de` to generate/check one language. `--check` verifies catalogues and compares existing outputs with the expected complete result without writing. Automated tests do not replace visual inspection or linguistic review. No live import is performed by this workflow.
