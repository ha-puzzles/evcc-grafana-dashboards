---
name: update-test-system
description: Refresh the local Homebrew Grafana test instance before dashboard tests by starting it if needed, deleting this project's old test dashboards, and importing current language dashboards into evcc/<lang> folders with verified data source bindings.
---

# Update the Grafana test system

Run this workflow when asked to update the test system or refresh dashboards before dashboard tests. Creating or editing this skill does not execute it. Work from the current `evcc-grafana-dashboards` repository root; read its `AGENTS.md` and inspect the working tree. Store temporary files, backups and reports under `internal/codex/`. Do not export development dashboards, regenerate translations, commit or push unless requested.

## Configuration and readiness

- Read `TEST_GRAFANA_URL`, `TEST_GRAFANA_USER` and `TEST_GRAFANA_PASSWORD` from Git-ignored `internal/.env`. Parse only the required assignments as data: the shared file also contains unrelated settings and a Bash dashboard array. Do not execute it merely to obtain credentials. Do not print credentials or embed them in URLs, reports or dashboard files.
- Require the configured endpoint to be the local Mac instance (localhost or a loopback address), and reject redirects to nonlocal destinations. Never fall back to `DEV_GRAFANA_*` or a production Grafana instance. If required configuration is missing, report the missing key names.
- Check `brew services list` and the configured instance's `/api/health`. If the service is stopped, run `brew services start grafana`. Use `brew services restart grafana` if the running service is unhealthy and restarting is necessary. Wait for a healthy response before proceeding, with a bounded deadline (for example, 60 seconds) and short polling intervals. On failure, inspect the local service logs and report the concrete issue; do not proceed with deletion or imports.
- Verify authenticated access and discover the existing VictoriaMetrics data source. Use its actual local UID. Preserve Grafana built-in and expression data sources. If multiple suitable sources exist and configuration does not identify the intended one, ask which to use before deletion. Do not create or reconfigure data sources.

## Prepare the refresh

1. Discover language directories directly under `dashboards/` that contain dashboard JSON files, such as `en`, `de`, `fr`, `es`. Ignore backup, metadata and unrelated directories. Use the current files, including local changes; do not assume four languages or six dashboards. Fail on an empty source set.
2. Parse every dashboard, verify its title and UID, and reject duplicate UIDs across languages. Preserve the original English UIDs and translated language suffixes. Prepare import copies that resolve portable data source labels and applicable data source variables to the existing test VictoriaMetrics source. Leave repository JSON files unchanged. Check required plugins/API support before deleting old dashboards.
3. Inventory the existing test dashboards. The project refresh set consists of dashboards matching the current source UIDs, plus obsolete project dashboards positively identified from previous refresh reports or known project UIDs and metadata in the managed `evcc/<lang>` folders. Include known project dashboards in the legacy top-level language folders when migrating them. Folder membership or a broad `EVCC` tag alone is not sufficient to identify unrelated dashboards for deletion. If ownership is ambiguous, preserve the dashboard and report it.
4. Save the identified dashboards and folder metadata under an owner-only `internal/codex/` backup directory before deletion. Never clear the whole Grafana instance or delete unrelated dashboards, folders or data sources. Reuse existing folders rather than deleting them.

## Delete, upload and verify

1. Delete all positively identified old dashboards in the project refresh set **before uploading any replacements**. Verify deletion has completed; on failure, stop and report the partial state rather than testing stale dashboards.
2. Create or reuse a Grafana parent folder named `evcc` and nested child folders named for the discovered language directories. Use actual parent-child folder relationships, not flat folder names containing `/`. If nested folders are unavailable in the installed Grafana version/configuration, report the issue instead of silently using a different layout.
3. Upload each prepared dashboard to `evcc/<lang>` for its source language. Use the installed Grafana version's supported API or UI, with the local data source bindings and preserved UIDs. Keep same-language links, translated tab navigation, URL parameters and fragments intact.
4. Read back every dashboard. Verify the expected count, unique UIDs, language folder, the folder's `evcc` parent, rendered title and all applicable data source bindings. Check that links to dashboards in this project resolve to the intended language. Check data source health. A successful import alone does not prove queries or rendering work.
5. Report success only after the complete expected set is present and verified. If an import fails, stop dashboard tests, report the missing/failed dashboards and backup location, and retain recovery material. Do not claim success for a partial refresh. Do not blindly rerun the delete phase after a partial failure; inspect the current state first.

## Result

Report service readiness, deleted/imported counts per language, folder and data source verification, backup location, dashboard/folder links and any unresolved errors. Record the imported UID inventory under `internal/codex/` for identifying obsolete project dashboards on later runs. Report whether verification was API-only; visual checks and downstream dashboard tests remain the responsibility of the invoking workflow unless requested here.
