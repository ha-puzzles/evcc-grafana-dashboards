# Browser capture runbook

These lessons come from the completed screenshot runs on 15 November 2026. The verified local test-system refresh inventory and live language-folder listings remain authoritative; historical counts and English titles below are orientation, not a fixed capture list. Run update-test-system successfully before browser capture; use only TEST_GRAFANA_* from internal/.env, never the dev instance.

## Known layout

| Dashboard | UID | Observed tabs in display order |
| --- | --- | --- |
| EVCC: All-time | evcc-all-time-vm | Energy, Finances, System health |
| EVCC: Month | evcc-month | PV, Home, Costs, Battery |
| EVCC: Today | evcc-today | none |
| EVCC: Today - Details | evcc-details | PV, Consumption, Tarifs, Grid, Loadpoints |
| EVCC: Today - Mobile | evcc-today-mobile | none |
| EVCC: Year | evcc-year | PV, Home, Battery, Vehicles |

The historical English run yielded six dashboards and 18 screenshots. Discover the current set independently for each language. Use actual localized titles and tabs, including their spelling; do not impose the historical English `Tarifs` label on translations. Save English images in `img/screenshots/` and non-English images in `img/screenshots/<lang>/`. Use readable title-based filenames: `<dashboard-title-slug>-<tab-slug>.png`, or `<dashboard-title-slug>.png` without tabs. For example, `evcc-all-time-energy.png`, `evcc-month-pv.png`, `evcc-today.png`, and `evcc-today-details-consumption.png`. Lowercase the actual title, replace spaces/punctuation with hyphens, collapse repeated hyphens, and trim edge hyphens. Do not use dashboard UIDs in screenshot filenames. The first run used UID-based filenames; these are obsolete and should not be reused. Keep UID only as an internal manifest identity. Resolve any slug collision with readable distinguishing title/tab words; report ambiguity if titles provide no distinction.

## Efficient browser setup

Use `mcp__cua_repl` for browser interaction. Follow its first-call initialization rule and read the returned documentation. No Grafana MCP tool discovered in the first run provided browser screenshots. Do not spend time searching for local Playwright installations or installing another browser when CUA is available.

1. Read the base URL and credentials from the clone's `internal/.env` as described in the skill. Create **one** IAB tab at the verified local `evcc/<lang>` folder URL resolved against that base URL; reuse it across language folders. Reuse it for the entire capture run. Navigate using URLs read from the live folder listing, not guessed slugs.
2. Obtain the browser's `viewport` capability and read its documentation. Set `{width:1600,height:1200}`. Process all desktop dashboards first, then Mobile at `{width:730,height:1200}`.
3. After resizing, check the actual target page with read-only DOM evaluation: `({width:window.innerWidth,height:window.innerHeight})`. Verify the first saved image's dimensions immediately as well. A successful `viewport.set()` call alone is insufficient.
4. The first run showed that newly created tabs did not inherit the override, and a later browser-level resize affected a different tab from the one being captured. Keeping only one capture tab avoids that ambiguity. Do not assume a resize affects an existing target when other tabs are present; verify it.
5. Enable kiosk mode on each dashboard capture URL by adding `kiosk=true`: use `&kiosk=true` when query parameters already exist, or `?kiosk=true` otherwise. Also set `theme=light` for every dashboard capture. Visually confirm Light mode after loading; do not rely on the current account or system theme. Preserve theme, time-range, variable, and tab parameters. Verify kiosk mode remains enabled after selecting Yesterday, switching tabs, and reloading; restore it if navigation strips the parameter, then wait for all data again. On the tested Grafana 13.1.1 instance this hides the global header, sidebar, and dashboard editing/sharing actions. Dashboard variables, time/refresh controls, links, tabs, and the Grafana footer remain visible. That is the observed `kiosk=true` result; do not spend calls trying to remove those remaining controls or change dashboard layouts. Do not open dashboard edit mode.
6. If logged out, fill the observed username/password inputs and click Log in. Wait for the folder listing; the login button may briefly say `Logging in...`. Do not save credentials in the browser.

Read the screenshot documentation once. In the first run, IAB's screenshot API returned **JPEG**, not PNG, regardless of the intended output extension. Save its original bytes as `.jpg` in a temporary directory; convert to PNG afterward with macOS `sips`. This conversion changes format only, not dimensions or quality already present in the JPEG.

## Discovery and navigation

For each discovered language, read all project dashboard links from its nested `evcc/<lang>` folder, including subsequent result pages, and reconcile them with the refresh inventory. Keep language-suffixed UIDs, translated `dtab` parameters, tags and dropdown filters intact; follow same-language navigation only. Save each real title and href. Use one DOM extraction of those links rather than six separate lookups. Inspect each dashboard's `tab` roles once; store names in display order. Recheck tabs after selection for nested tab layouts.

Use documented Playwright locators grounded in the current snapshot, for example `getByRole('tab', {name:'Finances', exact:true})`. After an action, inspect the resulting state before deciding the next action. Avoid printing full accessibility/DOM trees repeatedly: after initial discovery, return selected tab, time range, loading/error lines, and relevant panel data only. Parse URL parameters locally and print only the required kiosk/range/tab values; repeatedly printing full URLs with every default variable adds no useful evidence. Batch saving a verified view, selecting the next observed tab, and inspecting its state into one call. On the next call, wait for completion and inspect its data before capture; do not mistake the immediate post-click shell for readiness.

Set Light mode, kiosk mode, and the required calendar range **before the first navigation** to each dashboard:

| Dashboard | Range | `from` and `to` (both) |
| --- | --- | --- |
| Today, Today - Details, Today - Mobile | Yesterday | `now-1d/d` |
| Month | Previous calendar month | `now-1M/M` |
| Year | Previous calendar year | `now-1y/y` |
| All-time / other | Saved default | Preserve existing bounds |

Use the dashboard timezone for calendar boundaries. Preserve uppercase `M` for months; these are complete calendar periods, not rolling 30-day or 365-day windows. Apply the same range and Light mode to every tab. Build the URL from the live folder href using `URL` and `searchParams.set`, preserving any existing parameters:

```javascript
const captureUrl = new URL(discoveredDashboardUrl);
captureUrl.searchParams.set("kiosk", "true");
captureUrl.searchParams.set("theme", "light");
// Match the corresponding English source dashboard/file to the range table above.
// Localized titles differ; Mobile viewport rules also follow source identity.
// Example for Month; use now-1y/y for Year, now-1d/d for one-day views.
captureUrl.searchParams.set("from", "now-1M/M");
captureUrl.searchParams.set("to", "now-1M/M");
await tab.goto(captureUrl.href);
```

In the latest full run, initial navigation with these parameters captured all 18 views without a range warning or corrective reload. This is an observed improvement, not a guarantee; retain the reload fallback. Clicking Yesterday after loading Today previously caused transient **Data outside time range** overlays. Use the visible Yesterday link as a fallback if the direct range is not applied, then restore kiosk mode if the link drops it.

Verify the requested range in the rendered range control and the `from`/`to` URL parameters: Yesterday for one-day dashboards, the previous month for Month, and the previous year for Year. Link wording may be `Last month` or `Previous year`; verify the actual calendar bounds. Verify `theme=light` in the URL and Light mode visually. On desktop it is text; on narrow Mobile it may be an icon with the accessible name `Time range selected: Yesterday`. Tab clicks preserved kiosk mode and the range in the latest run, so use those clicks rather than reloading each tab. Grafana may rewrite the URL slug and add variables, timezone, refresh, and `dtab` parameters; accept that normalization and preserve the resulting URL when reloading.

## Wait for real data on every view

Tab selection initially produced headings with no data, sometimes **before** loading indicators appeared. A single snapshot with no spinner immediately after clicking was therefore a false readiness signal.

For each dashboard/tab:

1. Confirm the intended dashboard, selected tab, and time range in the current DOM.
2. Wait for data to appear in the visible panels, then check the completed state: no `status "Loading"`, `status "Panel loading bar"`, or refresh-control `Cancel` button; charts have legends/data or gauges/stat panels have values. The refresh control normally returns to `Refresh` when queries finish. Check panel content too, rather than relying on Refresh alone.
3. Use locator waits for observed controls or data. Some waits in the first run timed out sooner than the requested timeout; inspect the actual state after a timeout rather than treating it as a data failure or blindly reissuing the same wait. Do not repeatedly dump unchanged trees.
4. All-time Finances took substantially longer than simpler tabs. Allow those queries to finish instead of navigating away. Loaded views showed values in PV payback, Battery payback, and each Driving costs panel as well as the electricity panels.
5. If **Data outside time range** appears, reload the current page once with kiosk mode, `theme=light`, the selected time range, and tab preserved. Wait for all panels to load again, confirm the selected tab/range, and check that the warning cleared before capturing. In the second run, reloading Yesterday on Today and Today - Mobile cleared these overlays. Do not click **Zoom to data**, which would change the requested full-day range. If the warning persists after one reload, report the affected view; avoid an unbounded reload loop.
6. Save only after readiness is established. If a genuine empty-data or error state persists, distinguish it from loading and report it; do not invent values or change dashboard queries.

The requested output is a top-of-page viewport capture. Panels below the viewport may be lazy rendered; a heading alone below the fold is not evidence of a failed visible panel. If verifying those panels requires scrolling, return to the top before capture and recheck visible-panel readiness. Do not substitute a full-page screenshot.

## Save and record without state bugs

Create a fresh temporary directory under `internal/codex/` per run, with a manifest entry per expected view. Record language, corresponding English source file/identity, localized dashboard title, UID as internal identity only, actual localized tab label, language-specific output path, title-derived screenshot basename, and expected dimensions. Keep discovery order for gallery sections and the dashboard's tab order for screenshots.

For every successful capture, save the image and immediately persist its manifest entry to disk. Key records by language, UID, and tab identity, and replace that key on recapture instead of appending a duplicate. Store the actual capture URL with each record so kiosk mode, Light mode, the required calendar bounds, and tab identity can be checked without revisiting completed pages. In the first run a helper closure reassigned a REPL array while later calls saw an older binding; the manifest retained only six records although 18 images existed. Avoid closure-based reassignment of top-level REPL arrays. Read/update/write the on-disk manifest, or use one stable object without rebinding it. Before generating the gallery, compare its entries with the **discovered expected views**, not just a hardcoded total or the number of image files present.

Use `await tab.screenshot({fullPage:false})`. Save screenshot bytes using the CUA runtime's filesystem support. Never write credentials to capture files or manifests. Keep intermediate manifests under the Git-ignored `internal/codex/` directory.

## Finalize and verify once

Batch filesystem conversion and validation with `python3` and the installed `sips`; plain `python` was unavailable, and the system Python had neither Pillow nor PyYAML. Do not install image libraries merely to convert or inspect PNG dimensions.

Run from the repository root. Convert each manifest image without resizing (example temporary run directory):

```sh
sips -s format png internal/codex/screenshots/capture.jpg --out img/screenshots/capture.png
```

PNG dimensions can be checked using the Python standard library:

```python
import struct
from pathlib import Path
width, height = struct.unpack('>II', Path(png_path).read_bytes()[16:24])
```

Verify all images are 1600×1200 except Mobile at 730×1200. Fail before presenting completion if any dimension is wrong; recapture the affected view at the correct viewport. Never rescale it to pass validation.

Generate `dashboards/dashboards.md` for English and `dashboards/dashboards_<lang>.md` for every non-English language from the complete manifest. Use only matching-language images, linked relative to the galleries in `dashboards/` (`../img/screenshots/` for English, `../img/screenshots/<lang>/` otherwise), localized headings, actual localized dashboard/tab titles, localized alt text, and a brief description in the gallery language immediately above each image. Use `# Dashboards` for English and translate it for the other galleries. Immediately below each gallery’s H1, add the language switcher specified in SKILL.md: native language names, the current language in bold, and sibling-relative links to every other generated gallery. Validate all switcher targets. Verify coverage per language against the refreshed inventory and all discovered tabs, not historical totals. Describe Today, Today - Mobile, and every Today - Details tab as today’s real-time views, using “today” rather than “yesterday”; retain Yesterday as the screenshot range to illustrate a full day. Describe Month and Year as views of the current calendar month and current calendar year, respectively, while retaining the previous calendar month/year as capture ranges to illustrate complete periods. Verify all links resolve. Review each screenshot visually; small temporary thumbnails created with `sips -Z 400` made review economical. Thumbnail resizing is for QA only; deliver the untouched-size converted captures. Check for Light mode, the requested calendar period, loading placeholders, unexpected menus, wrong tabs, and errors. Report confirmed problems without silently fixing live dashboards.

Reset temporary viewport overrides and send the required CUA completion summary after the browser work is finished. Review git status and whitespace, then report counts per language, link every gallery and embed a representative final screenshot in the response. Leave commit/push to a separate instruction.
