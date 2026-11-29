---
name: export-dashboards
description: Download the current dashboards from Grafana and update the dashboards in the cloned GitHub repository. Use when the user wants to export or download the EVCC dashboards or update them in the local repository.
---

# Export dashboards

Paths are relative to the root of the current `evcc-grafana-dashboards` Git repository. Run repository commands from that directory; locate the root with `git rev-parse --show-toplevel` if needed. Store internal working files under `internal/codex/`.

1. In the current local `evcc-grafana-dashboards` repository, check the applicable `AGENTS.md` instructions, the current branch, and the working tree status. Read the relevant documentation listed in `internal/codex/DOKUMENTATIONSUEBERSICHT.md` (if available locally; otherwise use the current original sources), along with the exporter documentation and export script. Do not switch branches without checking first.
2. Before exporting, recursively back up the contents of all JSON files under `dashboards/en` to a temporary directory under `internal/codex/`. Record relative paths and existing Git changes so that export changes can be distinguished from pre-existing local changes.
3. From the repository, run the existing local script without additional parameters. The export accesses the Grafana instance at `https://grafana.crstn.eu/`. This access previously failed in the network sandbox with `curl: (6) Could not resolve host`; the same export succeeded with expanded network access. Therefore, when network access is restricted, run the export directly through `exec_command` with `sandbox_permissions: "require_escalated"` instead of first attempting a sandbox run that is expected to fail. Set `justification` to explain that access to the Grafana instance is needed for the requested dashboard export. The applicable approval review still applies; if access is denied, report the reason and do not bypass it. Local preliminary checks do not require expanded access.

   ```bash
   bash internal/grafana-exporter/export-dashboards.sh
   ```

   Use the shared configuration in `internal/.env`, with `DEV_GRAFANA_URL`, `DEV_GRAFANA_USER`, `DEV_GRAFANA_PASSWORD`, and `DEV_GRAFANA_NAMESPACE`; `TEST_GRAFANA_*` is reserved exclusively for the local test instance. Do not print credentials. If the repository, script, or required connections are unavailable, report the specific cause. Do not fall back to another Grafana instance or repository clone.
4. After execution, create a text diff of the JSON files between the backup taken immediately before the run and the destination directory afterward, for example with `diff -ru` or `git diff --no-index` between the two directories. An additional byte-by-byte comparison is unnecessary. Distinguish newly created, modified, and removed files. Compare only the before and after states, not against HEAD: pre-existing changes were not caused by this run. Exit code 1 from these diff commands means differences were found and is not an execution error.
5. Validate new and modified files as JSON. Read dashboard titles from `spec.title` for Grafana V2 resources, or from `title` or `dashboard.title` for classic exports; use the backup for removed files. If a title is missing, use the filename and explicitly identify it as a fallback.
6. Report the execution status and the number of dashboards changed by this run in German. For each affected dashboard, list its title, relative file path, and status (modified, new, or removed). If nothing changed, explicitly state that no dashboard JSON files were changed by this run. If the script fails, also report any partial changes and JSON errors; do not claim complete success.
7. Do not make additional edits to dashboard content or commit or push changes unless the user separately requests it. Remove the temporary backup after reviewing the results.
