---
name: localize-dashboards
description: Review English EVCC dashboard text, incrementally translate German, French and Spanish catalogues, generate localized dashboards, run localization tests and verify uploads in local Grafana.
---

# Localize EVCC dashboards

Local project paths are relative to the current `evcc-grafana-dashboards` Git repository root. Run repository commands from that root; resolve it with `git rev-parse --show-toplevel` when needed. Store internal working files under `internal/codex/`. Paths to supporting references are relative to this skill directory.

Use the current `evcc-grafana-dashboards` repository. Read its instructions and check the working tree. Exporting source dashboards, committing and pushing need a user request. Import into the local Homebrew Grafana test instance is part of this workflow and is authorized; do not upload to the production Grafana instance.

## Context

EVCC manages EV charging alongside solar photovoltaic (PV) generation, home consumption, grid import and feed-in, stationary battery storage and electricity tariffs. Distinguish power from energy, stationary battery charging from EV charging, self-consumption from self-sufficiency. Use consistent domain terminology. Preserve brands, units, technical examples and placeholders. Stellplatz and Garage are user-customized loadpoint names, including variants ending in ` Ø`; preserve them. Exclusions live in `internal/l10n/exclusions.json`.

## Workflow

1. From the repository run `python3 internal/l10n/l10n-extract-strings.py`. Report new and changed English labels, old/new wording and dashboard/widget locations. Its JSON report includes removed labels and pending translation IDs per language. Repeated extraction must not hide pending work.
2. Before translation, review the current English catalogue for grammar, spelling and clarity within this domain. Pause only when this review identifies concrete mistakes, errors or suggested improvements. Present each finding with source text, suggested correction and dashboard/widget location. If there are no findings, continue automatically through translation, generation, tests, upload verification and opening Safari; do not request a routine confirmation. Do not treat previously reported findings as unresolved without checking the current source, and do not repeatedly pause for wording the user has explicitly accepted. If findings requiring confirmation exist, **Stop and wait for explicit user confirmation before translation or generation.** Never silently correct English sources. The user may correct Grafana and request export, authorize local corrections, or confirm continuing with current wording. After corrections rerun extraction and review. Do not export over local corrections without instruction.
3. AI translates only pending entries into `internal/l10n/labels/de.json`, `fr.json` and `es.json`. Preserve unchanged current translations exactly. Each target has `{"version":1,"messages":{"label-ID":{"source_revision":"revision from en.json","translation":"translated text"}}}`. Copy source revisions exactly. Use source text and occurrence context; let Python handle extraction and generation. Identical strings share a translation. Intentionally unchanged terms such as CO2 are valid; do not copy untranslated prose to satisfy completeness. Preserve placeholders, Markdown structure, units, URLs and literal regex examples.
4. Run `python3 internal/l10n/l10n-translate-dashboards.py`. It creates `dashboards/de`, `dashboards/fr`, `dashboards/es` with language-suffixed UIDs and matching local navigation. Translate `dtab` parameters to the exact translated tab titles, including legacy `tarifs` links, and suffix dashboard tags and dashboard-dropdown tag filters so each language menu lists only that language. Include override data-link titles stored in `links` property values in extraction. English UIDs and sources stay unchanged. Missing/stale translations and damaged placeholders cause failure before outputs are written.
5. Tests are required on every run: `python3 -m unittest discover -s internal/l10n -p 'test_*.py'`, `python3 internal/l10n/l10n-translate-dashboards.py --check`, and `git diff --check`. Review changes for terminology, untranslated prose, excluded names, UIDs and navigation. Report failures honestly. Structural tests do not prove visual or linguistic quality. After these checks pass, perform the local upload verification below.
6. Perform upload verification in the local Grafana test instance as described below.
7. Report source changes, translation counts by language, generated files, tests, local dashboard links and unresolved issues. Preserve existing backups and unrelated work.

## Catalogue mechanics

English entries contain source text, revision and occurrences. Exact-text matches retain IDs; confidently matched edits reuse IDs; ambiguous edits become removed/new. Target entries track the source revision, so missing/stale translations stay pending on repeated extraction. Removed target entries may remain for history but are ignored. Replacement uses contextual locations, never global substitution. Unsupported plugin-specific fields need explicit extraction rules and regression tests, not generic translation of every `name`, `text` or `value`.

## Upload verification: local Homebrew Grafana

Run this after translation, generation and local tests pass. The English-review confirmation gate still applies before translation.

- Use [update-test-system](../update-test-system/SKILL.md) to refresh the local test instance. This starts Grafana if necessary, waits for readiness, deletes this project's old test dashboards before uploading replacements, and imports the current language sets into nested `evcc/<lang>` folders with verified local VictoriaMetrics bindings. Do not use the previous flat-folder or in-place-update procedure.
- After the refresh succeeds, open representative dashboards in each language and check rendering, query errors, translated labels and navigation. Distinguish successful import from successful data queries; report missing plugins, unreachable data sources or other failures explicitly.
- Report imported counts per language, verification results and local dashboard links. Never claim visual verification if only API checks ran. If startup, authentication or import fails, report the concrete failure without switching Grafana instances.

- After upload verification, open Safari to the local Grafana dashboard folder overview, using the verified local instance URL and its supported folder-browsing route. Show the `evcc` folder and its language subfolders so the user can browse the imported dashboards. Use `open -a Safari <local-folder-overview-url>` on this Mac. Do not include credentials in the URL.
