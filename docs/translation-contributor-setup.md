# Translation contributor setup

See [Localization maintainer workflow](localization-maintainer-workflow.md) for the current workflow and catalogue schema.

Translate pending entries in `internal/l10n/labels/de.json`, `fr.json` or `es.json`. Preserve existing current translations, source revisions, technical placeholders, units and user-defined loadpoint names. Use EVCC solar, home energy, battery and EV charging terminology consistently. Do not edit generated `dashboards/de/`, `dashboards/fr/` or `dashboards/es/` files directly.

English sources are in `dashboards/en/`. Report grammar/spelling errors before translating; the localization skill stops and awaits user confirmation when errors are found. Run the documented generation and tests before submitting changes.
