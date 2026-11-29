---
name: update-screenshots
description: Refresh local test Grafana, capture EVCC dashboards in every available language, and regenerate English and localized screenshot galleries.
---

# Update screenshots

Local project paths are relative to the current `evcc-grafana-dashboards` Git repository root. Run repository commands from that root; resolve it with `git rev-parse --show-toplevel` when needed. Store internal working files under `internal/codex/`. Paths to supporting references are relative to this skill directory.

Update screenshots from the local Homebrew Grafana test instance and the language galleries in the current repository. Editing this skill does not execute the refresh or take screenshots.

## Source and access

Before any capture, run [update-test-system](../update-test-system/SKILL.md) to deploy and verify the latest repository dashboards. Proceed only after the complete refresh succeeds. If it fails, report the partial state and stop screenshot work; never capture stale dashboards or switch instances.

Read `TEST_GRAFANA_URL`, `TEST_GRAFANA_USER`, and `TEST_GRAFANA_PASSWORD` from Git-ignored `internal/.env`. Parse only the required assignments as data; do not source the shared Bash configuration merely to obtain credentials. Require localhost or a loopback address and reject nonlocal redirects. Never use `DEV_GRAFANA_*` or production Grafana for captures. Do not print credentials or include them in URLs, images, manifests, Markdown, or reports. Report missing configuration by key name.

Use the refresh inventory and actual nested `evcc/<lang>` folders to discover all imported project dashboards for each language directory under `dashboards/` containing JSON. Include English and every available translation (currently German `de`, French `fr`, and Spanish `es`); do not hardcode counts or folder UIDs. Match source UIDs to live imported dashboards, inspect all listing pages, and capture every dashboard, including Mobile, and every tab. Exclude unrelated dashboards. Use actual local links and folder relationships, preserving any base-path prefix, with an authenticated session for the test instance.

Read the navigation conventions in [localize-dashboards](../localize-dashboards/SKILL.md): translated dashboards use language-suffixed UIDs, translated `dtab` values matching actual tab titles, and language-specific tags and dropdown filters. Preserve these identities and same-language links. Do not run translation extraction or generation as part of screenshot work. If a localized dashboard is missing or links cross languages, report the issue rather than substituting English content.

## Execution guide

Before browser work, read [references/browser-runbook.md](references/browser-runbook.md). It records the tested CUA workflow, known dashboard/tab identities, viewport pitfalls, data-readiness checks, JPEG-to-PNG conversion, and manifest validation from the completed runs. Use one capture tab, verify its actual dimensions, persist each capture record to disk, and batch final conversion/gallery checks. Rediscover live dashboards and tabs; the recorded list is only a baseline.

## Capture workflow

1. Read the project's `AGENTS.md`, the local documentation entry point, and any instructions in the clone. Check the clone's branch and working tree without changing branches or discarding unrelated edits.
2. For every language, map each dashboard to its corresponding English source file to apply the Mobile viewport and calendar-range rules below, regardless of localized titles. After the successful test-system refresh, use browser automation capable of setting an exact viewport and saving PNG screenshots. Set the browser content viewport to **1600 × 1200 pixels** for every dashboard except **Today - Mobile**, which uses **730 × 1200 pixels**. Use device scale factor 1 when available; verify the saved PNG dimensions. If the available browser cannot set these dimensions, report the limitation rather than silently approximating them.
3. Capture every dashboard and every tab in **Light mode**. Set `theme=light` on the initial capture URL and visually verify a light background before saving. Preserve this parameter across tab changes, range changes, and reloads; use the per-URL setting rather than changing the saved user preference. Load every dashboard in **kiosk mode** before taking screenshots: add `kiosk=true` to its URL (`&kiosk=true` when a query string already exists, otherwise `?kiosk=true`). Preserve the selected time range, variables, and tab parameters. Ensure kiosk mode remains enabled after selecting Yesterday, switching tabs, or reloading; if navigation removes it, restore it and wait for all data again before capture. For every dashboard and every tab, wait until all data has loaded before taking a screenshot. Verify that no panel loading indicators remain and that all panels have finished rendering their data; a visible dashboard shell or selected tab alone is not sufficient. If loading does not complete, report the affected view and do not pass off a loading-state capture as complete. Ensure menus, tooltips, and login prompts are absent. For the one-day dashboards **Today**, **Today - Mobile**, and **Today - Details**, set `from=now-1d/d` and `to=now-1d/d` together with `kiosk=true` on the initial dashboard URL, so **Yesterday** is selected from the first load and every screenshot shows a complete calendar day in the dashboard's timezone (`from=now-1d/d`, `to=now-1d/d`). Keep Yesterday selected for every tab and verify the selected time range before capture. For **Month**, use the complete **previous calendar month** (`from=now-1M/M`, `to=now-1M/M`). For **Year**, use the complete **previous calendar year** (`from=now-1y/y`, `to=now-1y/y`). Set these bounds on the initial capture URL and keep them for every tab. Calendar boundaries follow the dashboard timezone; uppercase `M` means month. For **All-time** and other dashboards, retain their default time range. Keep default variables unless the user specifies alternatives. Do not save changes to Grafana dashboards.
4. If the dashboard uses tabs, visit every tab and capture each separately after its panels render, including the initially selected tab. Inspect nested tabs if present and cover each distinct view. Record the dashboard title, tab title, and output path so the gallery reflects actual captures.
5. Capture the viewport, not a full-page image; scrolling must not change the requested output height. Do not resize or crop a differently sized capture to imitate the requested browser dimensions. If content extends below the viewport, retain the requested viewport capture.
6. Save English PNGs directly under `img/screenshots/` to preserve existing gallery paths. Create `img/screenshots/<lang>/` for each non-English language, for example `de`, `fr`, and `es`, and save that language’s captures there. Record language and source dashboard identity as well as localized titles. Derive user-friendly filenames from the actual dashboard title, never from its cryptic UID. Convert the title to lowercase, replace spaces and punctuation with hyphens, and collapse repeated hyphens (for example, `EVCC: Today - Details` becomes `evcc-today-details.png`). For tabbed dashboards append the readable tab name, such as `evcc-today-details-consumption.png`. Reuse existing filenames only when they follow this title-based convention. Overwrite corresponding existing screenshots as authorized. Avoid collisions between tabs or dashboards; do not delete unrelated files.
7. Inspect captures for correct dimensions, loaded content, and the intended active tab. If any panel shows **Data outside time range**, reload the current dashboard while preserving the selected time range and tab, wait until all data has loaded again, and recheck the warning before capture. A reload typically clears this sporadic Grafana issue. If it persists after one reload, report it rather than repeatedly reloading or changing the selected range. Retry a transient loading failure; report persistent panel errors or inaccessible dashboards truthfully. Never claim a missing view was captured.

## Gallery

Place a language switcher immediately below the H1 and before the first dashboard section in every gallery. Include every generated language gallery in the same order, using native language names (currently English, Deutsch, Français, Español). Render the current language in bold without a link; link the others using sibling-relative filenames such as `dashboards.md` and `dashboards_de.md`. Build the switcher from the generated gallery set rather than assuming a fixed set of languages, and verify that every target exists. For example, in the English gallery: `**English** | [Deutsch](dashboards_de.md) | [Français](dashboards_fr.md) | [Español](dashboards_es.md)`.

Create or overwrite `dashboards/dashboards.md` for English, and `dashboards/dashboards_<lang>.md` for each non-English language (for example `dashboards/dashboards_de.md`, `dashboards/dashboards_fr.md`, and `dashboards/dashboards_es.md`). Each gallery includes only its language’s captures: Paths in these Markdown files are relative to `dashboards/`: English links use `../img/screenshots/<filename>.png`, and translated links use `../img/screenshots/<lang>/<filename>.png`. Use exactly `# Dashboards` as the English H1 and its translation for other languages; use actual localized dashboard titles as H2 and tab titles as captions or H3. Under each H2, embed all its screenshots with relative paths. Label tab screenshots with their tab names, using a caption or H3. Immediately above every screenshot, add a brief description in the gallery’s language (one or two sentences) of what the captured page or tab shows. Describe the visible charts and metrics based on the actual capture; do not infer unseen content. For Today, Today - Mobile, and Today - Details (including every tab), describe their intended use as today’s real-time dashboard and use “today” rather than “yesterday” in gallery descriptions. The screenshots still use Yesterday to illustrate a complete day; this capture choice must not change the descriptions to yesterday. For Month and Year, describe their intended use for the current calendar month and current calendar year, respectively. Do not describe them as the previous month or year just because the screenshots use completed periods. Keep the previous-calendar-month and previous-calendar-year capture ranges unchanged to illustrate complete periods. For other dashboards, describe the actual selected period. For example:

```markdown
# Dashboards

**English** | [Deutsch](dashboards_de.md) | [Français](dashboards_fr.md) | [Español](dashboards_es.md)

## EVCC: Today

Today’s real-time power flows, battery levels, energy totals, and electricity costs.

![EVCC: Today](../img/screenshots/evcc-today.png)

## Example dashboard with tabs

### Energy

Energy production and consumption compared over the selected period.

![Example dashboard — Energy](../img/screenshots/example-dashboard-energy.png)
```

Apply the intended-period wording above in each gallery’s language. Use localized alt text and captions; preserve brands and user-customized names such as Stellplatz and Garage. Include each discovered dashboard and each tab once per language, in a consistent order matching the corresponding English source dashboards. Use real titles and filenames, not the example placeholders. Verify that every image link resolves, each required view has a screenshot, and every screenshot has a brief description directly above it. When capture is incomplete, clearly identify the missing views rather than presenting the gallery as complete.

Report dashboard and screenshot counts per language, all gallery paths, test-system refresh status, and any unresolved or missing views by language. Validate coverage against the refresh inventory and discovered tabs for every language; files left over from earlier runs do not prove a current capture succeeded. Updating screenshots and the gallery does not itself authorize committing or pushing.
