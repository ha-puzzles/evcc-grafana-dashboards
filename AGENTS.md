# EVCC Grafana Dashboards

## Collaboration

- Be honest and avoid invented information. Explicitly say when you do not know something or are unsure.
- Disagree with reasons when a user's assumption appears incorrect. Do not sugarcoat answers in favor of ChatGPT.

## Project

- This project concerns the Grafana dashboards for EVCC, which the user develops.
- GitHub repository: https://github.com/ha-puzzles/evcc-grafana-dashboards

## Development environment

The following information comes from the user's chat on November 1, 2026. Verify the current state before working on the running system.

- Grafana with the current development snapshot runs on the Raspberry Pi `home.fritz.box`.
- According to the user, the Raspberry Pi is accessible via SSH. The username and credentials are not specified here.
- Grafana was set up there under `docker/grafana` using Docker Compose. The absolute path still needs verification.
- Dashboard URL: http://home:3000/dmi/d/evcc-today/evcc3a-today?orgId=1&from=now%2Fd&to=now%2Fd&timezone=browser&refresh=30s


## Language and display names

- The project language is US English.
- As part of the migration to VictoriaMetrics, the dashboard language is being changed to English.
- User-facing display names must not come directly from queries.
- Queries provide only a stable ID used to associate the corresponding override.
- Always set English display names through an override and its associated `Display name` field (called “display label” in the user's chat).

## Tests

- Before running dashboard tests, run the [update-test-system](.agents/skills/update-test-system/SKILL.md) skill to ensure the test system contains the current dashboards. Proceed with dashboard tests only after the refresh and verification succeed.

- Always use the Grafana test instance installed locally on this Mac for tests. Do not test against the production Grafana instance.
- Read the URL and credentials from `internal/.env` in `/Users/cschlipf/git/evcc-grafana-dashboards` (`TEST_GRAFANA_URL`, `TEST_GRAFANA_USER`, `TEST_GRAFANA_PASSWORD`). This file must remain Git-ignored and untracked; do not print credentials or store them in skills.
- Check the local service status before testing. If Grafana is not running, start it with `brew services start grafana`; use `brew services restart grafana` when a restart is needed. Then verify that the local instance is reachable.

## Internal Codex artifacts

- Store all local files created by Codex for its internal workflows under `internal/codex/` in the repository. This includes working notes, internal documentation, plans, backups, logs, verification results and temporary files. Use task-specific subdirectories as needed.
- `internal/codex/` is Git-ignored. Do not add its contents with `git add -f`. Avoid unnecessarily storing or displaying confidential information there as well.
- Intended project deliverables such as source code, dashboards, tests, skills and documentation explicitly intended for publication still belong in their appropriate repository locations. File paths automatically prescribed by tools and necessary backups on remote target systems are exempt.
- The local documentation overview and historical metric mapping, when present, are under `internal/codex/`. Because this directory is not versioned, consult the current original repository sources when files are missing and explicitly identify any missing historical context.
