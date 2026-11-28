# Resource packs • Stage 11A

## Driver routes and saved settings

`ActivateWindow(SkinSettings)` opens the existing Aura Skin Settings window.
The unchanged topbar route is `ReplaceWindow(SkinSettings)`.
Focus category **Resource packs** `9010`, then Right to weather row `9051`.
Rows `9051` → `9052` → `9053` wrap with Up/Down. Left returns to `9010`.
All three rows are ordinary mouse-clickable Aura settings buttons.

| Row | Setting prefix | Native type prefix |
| --- | --- | --- |
| `9051` Weather icons | `weather.icons` | `resource.images.weathericons` |
| `9052` Movie genre icons | `aura.resource.moviegenres` | `resource.images.moviegenreicons` |
| `9053` Studio icons | `aura.resource.studios` | `resource.images.studios` |

Exact action template:
`RunScript(script.image.resource.select,property=PREFIX&type=TYPE)`.
XML escapes the ampersand as `&amp;`. This is one argument after the script ID,
not two comma-separated arguments. The script splits `sys.argv[1]` on `&`.
Existing MyWeather button `9006` and weather menu icon action keep their exact
`weather.icons` route and saved values. No migration or startup writes occur.

## Audited selector and dependencies

Read-only audit used retained Stage 1 `official/source/` manifests,
`script.image.resource.select/default.py`, `lib/select.py` and resource
`info.xml` files. These are exact versioned source receipts, not a fresh device
inspection. The installed-baseline receipt was permission-blocked this session,
so reconciliation with installed versions remains pending.

| Dependency | Retained source version | Manifest minimum, unchanged |
| --- | --- | --- |
| Image Resource Select | `3.0.2` | `0.0.5` |
| Weather Icons - White | `0.0.6` | `0.0.6` |
| Movie Genre Icons - Transparent | `0.0.6` | `0.0.6` |
| Studio Icons - White | `0.0.34` | `0.0.25` |

Selector 3.0.2 enumerates `kodi.resource.images` add-ons and filters IDs with
`startswith(type)`. A chosen pack registers `PREFIX.name` and
`PREFIX.path=resource://ADDON_ID/`. Flat packs set `.ext` with its leading dot
and reset `.multi`. Subfolder packs set `.multi` and reset `.ext`.
`info.xml` supplies `format` and `subfolders`, with `png` and `false` on failure.
The three retained default packs declare `png` and `false`.

**Skin default restores default** by resetting `.name`, `.path`, `.ext` and `.multi`.
Selector entry 0 uses Kodi localized string `15109`, displayed as **Skin default**
in Kodi 21.3 English, as confirmed by the owner's native screenshot, not **None**.
Cancel returns a negative index and preserves all four values. Selecting
**Get more** preserves them and opens
`ActivateWindow(AddonBrowser, addons://repository.xbmc.org/kodi.resource.images/,return)`.
Installation requires another deliberate user action in the official repository.
Aura adds no install action, dependency, downloader, service, runtime Python or asset.
Existing dependency management routes are unchanged.

Stage 11 safe official storage also contains coloured candidate ZIP receipts:
weather `0.0.6`, movie genres `0.0.8`, studios `0.0.24`.
Their filenames alone are not an installed-version or compatible-rendering audit.
No ZIP was extracted, installed or repackaged here.

## Defaults, format and provider boundary

An empty `.path` shows the localized true default even if a stale `.name` exists.
A saved path shows `.name`, with the path itself as a legacy nameless fallback.
English fallback labels are `31500`–`31507` in the existing language catalogue.

- Weather default is the weather provider's `Current.ConditionIcon` and daily
  condition icons, not necessarily Weather Icons - White. The existing weather
  renderer uses `FanartCode.png` for selected flat packs and code-named folders
  when the saved path contains `animated`. Stage 11A preserves that behavior,
  including its existing limitations. It does not replace it with `.ext/.multi`.
- Movie genres retain `resource://resource.images.moviegenreicons.transparent/`
  plus `ListItem.Label` and `.png`, conditional on the existing dependency.
- Studios retain `resource://resource.images.studios.white/` plus the existing
  studio/label value and `.png`, with existing view-specific fallback artwork.

Selecting genres or studios only saves settings in A. It does not change any
rendered view. Stage 11B must verify exact names, missing-icon fallbacks,
format/subfolder compatibility and rendering independently after A passes natively.
Resource selection is not metadata scraping or provider configuration. Weather
provider settings, TMDb, artwork downloads and other enrichment remain untouched.
Country flags, music genres, weather fanart, ratings and other categories are
deferred pending an exact compatible resource-to-consumer mapping.

## Qualification pending

Source contracts cover arguments, labels, defaults, saved values and navigation.
They do not emulate Kodi dialogs. Native focus retention relies on the modal
selector returning to the still-open Skin Settings row, without a second focus
action racing the asynchronous script. No new window or runtime path is added.

The native driver must exercise each row with keyboard and mouse, select a pack,
reopen with saved values, Cancel, then Skin default and confirm all four settings reset.
Verify the same row remains focused after each modal close, including a nameless
legacy weather selection. Separately test Get more and Back from the repository.
Verify provider-icon defaults and unchanged weather routes, startup/Home,
preferences and mandatory dependencies. Test absent/disabled selector behavior.
Omega Toolkit static validation is permission-blocked in this source-only session.
Native qualification, packaging and independent review remain pending with Codex.
Stage 11B is not authorized until A passes natively.
