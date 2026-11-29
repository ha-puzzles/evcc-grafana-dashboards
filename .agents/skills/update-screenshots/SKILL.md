---
name: update-screenshots
description: Update the screenshots of all EVCC dashboards and regenerate the screenshot gallery in dashboards.md in the EVCC Grafana git clone.
---

# Update screenshots

Local project paths are relative to the current `evcc-grafana-dashboards` Git repository root. Run repository commands from that root; resolve it with `git rev-parse --show-toplevel` when needed. Store internal working files under `internal/codex/`. Paths to supporting references are relative to this skill directory.

Update screenshots from live Grafana and the gallery in the current `evcc-grafana-dashboards` repository.

## Source and access

Read `DEV_GRAFANA_URL`, `DEV_GRAFANA_USER`, and `DEV_GRAFANA_PASSWORD` from the Git-ignored file `internal/.env` in the clone. Use these as the base URL and login credentials; do not hardcode connection details in this skill or its references. Do not print credentials or the full `.env` contents. If the file or a required value is missing, report the missing configuration without exposing secrets.

Open the EVCC folder at `dashboards/f/afc1n53if7rwgc/evcc?tag=EVCC` relative to the configured base URL, preserving any base-path prefix. Follow Grafana's normal redirects and use the live links it returns for subsequent navigation. Use an existing authenticated session for that instance, or log in with the configured credentials. Keep credentials out of screenshots, generated Markdown, tracked repository files, and reports.

Discover all dashboards in that folder carrying the `EVCC` tag. Use the current live listing rather than a fixed list or local exports. Include every matching dashboard, including Today - Mobile. If the listing is paginated, inspect all pages.

## Execution guide

Before browser work, read [references/browser-runbook.md](references/browser-runbook.md). It records the tested CUA workflow, known dashboard/tab identities, viewport pitfalls, data-readiness checks, JPEG-to-PNG conversion, and manifest validation from the completed runs. Use one capture tab, verify its actual dimensions, persist each capture record to disk, and batch final conversion/gallery checks. Rediscover live dashboards and tabs; the recorded list is only a baseline.

## Capture workflow

1. Read the project's `AGENTS.md`, the local documentation entry point, and any instructions in the clone. Check the clone's branch and working tree without changing branches or discarding unrelated edits.
2. Use browser automation capable of setting an exact viewport and saving PNG screenshots. Set the browser content viewport to **1600 × 1200 pixels** for every dashboard except **Today - Mobile**, which uses **730 × 1200 pixels**. Use device scale factor 1 when available; verify the saved PNG dimensions. If the available browser cannot set these dimensions, report the limitation rather than silently approximating them.
3. Capture every dashboard and every tab in **Light mode**. Set `theme=light` on the initial capture URL and visually verify a light background before saving. Preserve this parameter across tab changes, range changes, and reloads; use the per-URL setting rather than changing the saved user preference. Load every dashboard in **kiosk mode** before taking screenshots: add `kiosk=true` to its URL (`&kiosk=true` when a query string already exists, otherwise `?kiosk=true`). Preserve the selected time range, variables, and tab parameters. Ensure kiosk mode remains enabled after selecting Yesterday, switching tabs, or reloading; if navigation removes it, restore it and wait for all data again before capture. For every dashboard and every tab, wait until all data has loaded before taking a screenshot. Verify that no panel loading indicators remain and that all panels have finished rendering their data; a visible dashboard shell or selected tab alone is not sufficient. If loading does not complete, report the affected view and do not pass off a loading-state capture as complete. Ensure menus, tooltips, and login prompts are absent. For the one-day dashboards **Today**, **Today - Mobile**, and **Today - Details**, set `from=now-1d/d` and `to=now-1d/d` together with `kiosk=true` on the initial dashboard URL, so **Yesterday** is selected from the first load and every screenshot shows a complete calendar day in the dashboard's timezone (`from=now-1d/d`, `to=now-1d/d`). Keep Yesterday selected for every tab and verify the selected time range before capture. For **Month**, use the complete **previous calendar month** (`from=now-1M/M`, `to=now-1M/M`). For **Year**, use the complete **previous calendar year** (`from=now-1y/y`, `to=now-1y/y`). Set these bounds on the initial capture URL and keep them for every tab. Calendar boundaries follow the dashboard timezone; uppercase `M` means month. For **All-time** and other dashboards, retain their default time range. Keep default variables unless the user specifies alternatives. Do not save changes to Grafana dashboards.
4. If the dashboard uses tabs, visit every tab and capture each separately after its panels render, including the initially selected tab. Inspect nested tabs if present and cover each distinct view. Record the dashboard title, tab title, and output path so the gallery reflects actual captures.
5. Capture the viewport, not a full-page image; scrolling must not change the requested output height. Do not resize or crop a differently sized capture to imitate the requested browser dimensions. If content extends below the viewport, retain the requested viewport capture.
6. Save PNGs under `img/screenshots/` in the clone. Derive user-friendly filenames from the actual dashboard title, never from its cryptic UID. Convert the title to lowercase, replace spaces and punctuation with hyphens, and collapse repeated hyphens (for example, `EVCC: Today - Details` becomes `evcc-today-details.png`). For tabbed dashboards append the readable tab name, such as `evcc-today-details-consumption.png`. Reuse existing filenames only when they follow this title-based convention. Overwrite corresponding existing screenshots as authorized. Avoid collisions between tabs or dashboards; do not delete unrelated files.
7. Inspect captures for correct dimensions, loaded content, and the intended active tab. If any panel shows **Data outside time range**, reload the current dashboard while preserving the selected time range and tab, wait until all data has loaded again, and recheck the warning before capture. A reload typically clears this sporadic Grafana issue. If it persists after one reload, report it rather than repeatedly reloading or changing the selected range. Retry a transient loading failure; report persistent panel errors or inaccessible dashboards truthfully. Never claim a missing view was captured.

## Gallery

Create or overwrite `dashboards.md` in the clone's top level. Use exactly `# Dashboard` as the H1 and an H2 containing the actual dashboard title for each dashboard. Under each H2, embed all its screenshots with relative paths. Label tab screenshots with their tab names, using a caption or H3. Immediately above every screenshot, add a brief English description (one or two sentences) of what the captured page or tab shows. Describe the visible charts and metrics based on the actual capture; do not infer unseen content. For Today, Today - Mobile, and Today - Details (including every tab), describe their intended use as today’s real-time dashboard and use “today” rather than “yesterday” in gallery descriptions. The screenshots still use Yesterday to illustrate a complete day; this capture choice must not change the descriptions to yesterday. For Month and Year, describe their intended use for the current calendar month and current calendar year, respectively. Do not describe them as the previous month or year just because the screenshots use completed periods. Keep the previous-calendar-month and previous-calendar-year capture ranges unchanged to illustrate complete periods. For other dashboards, describe the actual selected period. For example:

```markdown
# Dashboard

## EVCC: Today

Today’s real-time power flows, battery levels, energy totals, and electricity costs.

![EVCC: Today](img/screenshots/evcc-today.png)

## Example dashboard with tabs

### Energy

Energy production and consumption compared over the selected period.

![Example dashboard — Energy](img/screenshots/example-dashboard-energy.png)
```

Include each discovered dashboard and each tab once, in a consistent order. Use real titles and filenames, not the example placeholders. Verify that every image link resolves, each required view has a screenshot, and every screenshot has a brief description directly above it. When capture is incomplete, clearly identify the missing views rather than presenting the gallery as complete.

Report the number of dashboards and screenshots updated, the gallery path, and any unresolved problems. Updating screenshots and the gallery does not itself authorize committing or pushing.
