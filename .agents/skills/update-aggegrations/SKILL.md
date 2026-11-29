---
name: update-aggegrations
description: Deploy the local EVCC VictoriaMetrics Python aggregation script and configuration to the configured SSH host, then run and monitor aggregation for a selected period. Use for requests to update aggregations, including “Aggregierungen aktualisieren”.
---

# Update aggregations

Local project paths are relative to the current `evcc-grafana-dashboards` Git repository root. Run repository commands from that root; resolve it with `git rev-parse --show-toplevel` when needed. Store internal working files under `internal/codex/`. Paths to supporting references are relative to this skill directory.

Deploy only the Python VM aggregation script and its configuration from the current local working copy, then execute the selected aggregation. Do not transfer Influx files or run Influx aggregation. Creating or editing this skill does not deploy files or start aggregation. Explicit user restrictions, such as installation only or read-only testing, take precedence.

## Environment configuration

Read environment-specific settings from the dashboard repository's Git-ignored, untracked `internal/.env`. Locate that repository using the project's `AGENTS.md`; do not assume the current working directory is the clone. Do not substitute another configuration file or silently use defaults when required settings are missing. Parse dotenv values as data, not executable shell code; do not print credentials or the whole file.

| Variable | Purpose |
| --- | --- |
| `AGG_SOURCE_REPO` | Absolute path to the local Git working copy |
| `AGG_SOURCE_SCRIPT` | Python source file, relative to `AGG_SOURCE_REPO` or absolute |
| `AGG_SOURCE_CONFIG` | Source configuration file, relative to `AGG_SOURCE_REPO` or absolute |
| `AGG_TARGET_HOST` | SSH/SCP destination using existing SSH configuration |
| `AGG_TARGET_DIR` | Absolute installation directory on that host |
| `AGG_TARGET_PYTHON` | Remote Python executable name or absolute path |
| `AGG_CALENDAR_TIMEZONE` | Timezone used to determine the current calendar date |
| `AGG_ALL_FROM` | First date for “All”, in `YYYY-MM-DD` format |

Resolve the source file paths against `AGG_SOURCE_REPO`. Preserve the script/configuration basenames on the target, and verify the configured pair follows the script's configuration-discovery rules before deployment. Use argument arrays and correct shell quoting for local and remote commands; do not interpolate unchecked dotenv values into shell code. Validate the timezone and start date, and reject malformed settings before remote changes.

Use the actual files from the current local working tree, including uncommitted changes and untracked files. Do not download files from GitHub, use a remote branch as the source, pull, reset, or change branches automatically. A commit alone does not fully identify a working copy.

Read the project's `AGENTS.md` and `internal/codex/DOKUMENTATIONSUEBERSICHT.md` (if present locally; otherwise use current repository sources), the clone's applicable instructions, and `scripts/README.md`. Historical descriptions are not evidence of current code or host state. General tests use the local Mac Grafana test instance and its `TEST_GRAFANA_*` settings in `internal/.env`, as specified by `AGENTS.md`; SSH deployment checks and an explicitly requested aggregation run target `AGG_TARGET_HOST`.

## Deploy

1. Check the local branch, HEAD and working tree. Confirm both source files exist. Create a temporary local snapshot of these two files and record SHA-256 checksums; validate and transfer exactly this snapshot. Report branch, HEAD and relevant local changes without exposing credentials or the full configuration. If a source file is missing, stop instead of substituting another source.
2. Check Python syntax without executing aggregation, for example using `compile(Path(...).read_text(), ..., 'exec')`. Run `python3 <snapshot>/<script-basename> --help` and check the intended options. Run the existing offline Python-port tests (`internal/tests/test_vm_python.py`, `test_vm_stored.py`, `test_vm_publication.py`). Syntax and help checks do not replace functional tests.
3. Via SSH to `AGG_TARGET_HOST`, check the user, destination directory, permissions, Python version and timezone data. Use `AGG_TARGET_PYTHON`; Python 3.9 or newer and the standard library including `zoneinfo` are required, with no additional packages. Use existing SSH configuration; do not invent credentials or disable host-key checking. Check for running aggregation jobs regardless of their implementation. Do not replace files or start overlapping work while an aggregation is active.
4. Back up existing destination files in a dated, owner-only directory on the target before replacing them. Transfer the local snapshot with SCP into a separate temporary directory. Compare its SHA-256 checksums with the local snapshot, then check syntax and `--help` using the target Python.
5. Privately compare the transferred configuration with the existing target configuration. Deployment includes replacing the `.conf`, but site-specific VM connection, authentication and `TIMEZONE` values must not silently be replaced by repository examples. If relevant values differ and the user has not already decided, identify only the affected key names and ask whether to use local source values or preserve existing site values before replacement. If preserving values, identify the resulting configuration as an adjusted local version and record its own checksum.
6. Install the verified files in `AGG_TARGET_DIR`: the Python script executable, the configuration with mode 600. Recheck installed checksums, syntax and help. Verify the effective configuration can be parsed by the script's Python configuration reader and its `TIMEZONE` can be resolved, without exposing secrets. If installation is incomplete, do not start aggregation; attempt recovery from the file backup and report the state. File backups do not roll back database changes. Do not delete other installed files or modify cron jobs.

**Important:** Date options write to VM by default. Explicitly use `--dry-run` for every read-only functional test. Help and syntax checks are not aggregation runs.

## Select a period and run

After successful deployment, ask: **“What should be updated: All, Today, Month or Year?”** If the user already specified an unambiguous period, use it without asking again. Respect explicitly requested individual dates or other ranges using the corresponding CLI options. Do not start a default run while a selection is pending. Do not run aggregation for an installation-only request.

Immediately before starting, determine the current year and month on the target using `AGG_CALENDAR_TIMEZONE`. Check that the effective configuration's `TIMEZONE` matches; clarify the calendar basis if it differs. Interpret month/day numbers as decimal even when they have leading zeros. Split the validated `AGG_ALL_FROM` date into decimal year, month and day.

Run the configured Python and installed script from `AGG_TARGET_DIR`:

| Selection | Arguments |
| --- | --- |
| All | `--from <startYear> <startMonth> <startDay>` from `AGG_ALL_FROM` |
| Today | `--today` |
| Month | `--month <currentYear> <currentMonth>` |
| Year | `--year <currentYear>` |

Execute via SSH to `AGG_TARGET_HOST`. Add `--dry-run` when a read-only test is explicitly requested. Normal date invocations replace existing VM aggregates; no additional write flag is needed. Invoking this skill with a period selection authorizes that run unless restricted to read-only testing. Do not ask for an additional blanket confirmation. Do not add options such as `--delete-aggregations`, run Influx aggregation or change cron jobs.

The Python implementation batches multi-day power/SoC queries into seven-day chunks by default. Day boundaries and labels remain local to the configured timezone. Missing source data or incomplete forecasts preserve old aggregates; missing tariffs may remove old cost values during publication. Delete and import are not transactional. Do not automatically retry writes after a failure.

Preserve the exit code even when redirecting logs. For long runs, use a monitorable process with an access-restricted log and separate completion status. A tool timeout must not unintentionally terminate the job or trigger a blind restart. If status is unclear, inspect the existing process first.

## Monitor output and report

Monitor stdout and stderr throughout the run and inspect the complete log at completion. Do not rely on the exit code or success message alone. Watch for HTTP/API errors, connection loss, authentication failures, Python exceptions/tracebacks, JSON/configuration errors, missing timezone data, and failed deletes or imports. Interpret repeated missing/skipped metrics using the installed code; missing data is not automatically an error.

Promptly report relevant findings with a sanitized log excerpt, date/metric and potential impact. Summarize identical repetitions. Do not send routine updates for unchanged normal operation. Explicitly report interrupted monitoring; absent output proves neither a stall nor success. Do not automatically repair or repeat writes solely because of a log finding.

Finally report the local source, branch/HEAD and working-tree state, installed checksums, configuration adjustments without secrets, transferred files, backup/log paths, period, mode (write or dry-run) and verified process status. Include errors and unresolved findings even if the exit code is zero. Claim success only after verifying the exit code and finding no apparent errors. Where appropriate, say “No apparent errors found in the monitored output”; do not infer complete numerical validation. A started run is not a completed run.
