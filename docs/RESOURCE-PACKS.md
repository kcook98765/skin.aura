# Resource packs

## Choose or reset a pack

Open **Settings → Skin settings → Resource packs**. Select **Weather icons**,
**Movie genre icons**, or **Studio icons**, then choose an installed pack.

* **Skin default** (entry 0, Kodi string `15109`) resets all four saved fields:
  `.name`, `.path`, `.ext` and `.multi`.
* **Cancel** keeps all four values.
* **Get more** opens the official image-resource repository and keeps the current
  choice. Installing an optional pack requires a separate deliberate user action.

Keyboard navigation uses category `9010`, Right to `9051`, Up/Down wrapping
through `9051`–`9053`, and Left back to the category. Mouse uses the same buttons.
Both settings lists reserve 80px for the footer. The nine-position category
highlight covers nine 80px rows in the 720px viewport. Category order, IDs and
existing left-menu navigation are preserved.

| Row | Saved property prefix | Selector type prefix |
| --- | --- | --- |
| `9051` Weather icons | `weather.icons` | `resource.images.weathericons` |
| `9052` Movie genre icons | `aura.resource.moviegenres` | `resource.images.moviegenreicons` |
| `9053` Studio icons | `aura.resource.studios` | `resource.images.studios` |

Actions use `RunScript(script.image.resource.select,property=PREFIX&type=TYPE)`.
XML escapes the ampersand as `&amp;`. Property and type form one script argument.
Selector 3.0.2 filters resource IDs with `startswith(type)` and saves `.name`,
`.path=resource://ADDON_ID/`, and either `.ext` (including its leading dot) or
`.multi`. Root-level `info.xml` supplies format/subfolders, with `png`/`false`
defaults when unreadable.

An empty saved path displays the default label, including when a stale name
exists. A selected path displays its saved name or, for older nameless choices,
the path itself. An absent or disabled selector disables the three selection
rows. Existing artwork remains available. The MyWeather `9006` button and weather
menu actions share `weather.icons`.

## Defaults and provider controls

Before selection, weather uses its provider icons, movie genres use Movie Genre
Icons - Transparent, and studios use Studio Icons - White. Optional choices leave
mandatory dependencies and their minimum versions unchanged. Aura installs no
optional packs automatically.

Enabled installed packs work offline independently of metadata enrichment.
Skin Info Service and Embuary Helper retain their separate resource/metadata
provider roles. Provider settings, local/online enrichment gates, cast routes and
startup behavior remain unchanged.

## Supported artwork and native scope

Movie genres and studios support **flat PNG/JPG** packs with selector `.ext`
metadata and absent `.multi`. Unsupported extensions or subfolder metadata keep
the default. Lookups use complete existing labels, including spaces and
punctuation. Labels receive no splitting, URL encoding, slugging or speculative
normalization. Combined or unmatched studio names retain the existing UI text.

Native movie-genre rows are identified through `videodb://movies/genres/` in
`ListItem.FolderPath` or a matching native genres container. Studio rows use
`videodb://movies/studios/` or `videodb://tvshows/studios/`, or matching native
studio containers. Both require non-parent folders with an empty DBType or the
corresponding `genre`/`studio` DBType. Movie/actor records, arbitrary plugin rows,
TV genres and music genres are excluded. General library posters, portraits and
native actor controls retain their existing behavior.

| Native image consumer | Lookup and default/fallback |
| --- | --- |
| `Includes_Weather.xml`, `Weather` current icon | Provider `Current.ConditionIcon` by default. Flat selection uses `Current.FanartCode` + selector `.ext`, with `.png` for old path-only settings. Dynamic fallback is `Current.ConditionIcon`. |
| Same file, `Weather_DailyForecast`, Day0–Day4 | All five instances share the parameterized include. Each uses `DayN.FanartCode`, with `DayN.OutlookIcon` as default and dynamic fallback. |
| Same file, both existing Multiimage controls | `.multi` selects code-named folders. A legacy path containing `animated` with absent `.ext` retains this route. Explicit flat metadata takes precedence. Timing, 256×256 geometry and alignment are preserved. |
| `Includes_Widgets.xml`, `Widget_Items_Genres` | Optional movie pack on native movie-genre rows. Original `Image_GenreIcons` and `DefaultGenres.png` apply before selection. |
| `Includes_View_Posters.xml`, item and focused genre-row images | Same movie-genre scope. Original `DefaultGenre.png` applies before selection. |
| `Includes_Object.xml`, `Object_BigPoster` live non-parent/no-art group in List view, selected genre image | Selected root + explicit `$PARAM[container]ListItem.Label` + `.ext`, with the transparent genre key as dynamic fallback. |
| `Includes_Widgets.xml`, `Widget_Items_Studios` | Native movie/TV studio folder rows use the entire `ListItem.Label`. Original `DefaultStudios.png` applies before selection. Other widget rows retain legacy artwork. |
| `Includes_View_Posters.xml`, item and focused studio-row images | Same studio scope and generic default. |
| `Includes_Object.xml`, same live non-parent/no-art group, selected studio image | Selected root + explicit `$PARAM[container]ListItem.Label` + `.ext`, with the white studio key as dynamic fallback. |
| `DialogVideoInfo.xml`, existing 161×109 studio image | Uses the entire existing `ListItem.Studio`. Default and dynamic fallback use the original white resource path. |

The live `Object_BigPoster` selected controls use the same geometry as the live
generic control, with `$PARAM[aspect]`, centered vertical alignment,
`scalediffuse="false"` and `diffuse/bigposter.png`. They have no custom border or
tint. Their mutually exclusive visibility preserves explicit `poster`,
`tvshow.poster` and `season.poster` art priority. Default or unsupported selections
retain the generic `$PARAM[variable]` / `DefaultAddonImages.png` image.

The old parent-only `Object_BigPoster` branch is outside optional-pack
consumption. Its legacy genre/studio children require non-parent rows inside a
parent-only gate. Its images and `DefaultFolder.png` remain unchanged.
`Includes_Images.xml` variables `Image_GenreIcons_Path`, `Image_GenreIcons` and
`Image_Poster` retain their legacy behavior. `Image_Poster` is outside selected
pack consumption.

Each consumer preserves its existing size, alignment, diffuse mask and alpha
handling. Existing tinted controls also tint colored packs. Transparent logos
have no layered default or new opaque backing.

## Local paths and fallback limits

Selected roots ending in `/` are used directly. Other roots receive one `/`,
producing paths such as `resource://ADDON_ID/Action.jpg`. Kodi resolves
`resource://` into the enabled add-on's resource directory and, when present,
`resources/Textures.xbt`. Keep the selector root intact. Appending `resources/`
or the archive name produces an incorrect resource path.

Kodi 21.3 `ResourceFile.cpp` checks the resource protocol, enabled add-on and
allowed paths. `ImageResource.cpp` permits PNG/JPG case-insensitively and resolves
`Textures.xbt`. The audited XBTF indexes contain lowercase keys. `XBTF.cpp` uses
exact map lookup. This audit establishes no universal request-lowercasing or
case-insensitive Linux loose-file guarantee. Use canonical selector
`resource://` IDs, correct loose-file names and readable permissions.

For static selected textures, missing entries, wrong extensions, inaccessible
files and disabled/missing packs trigger Kodi's allocation-failure fallback to
the original weather provider icon, transparent genre key or white studio key.
This uses native texture loading without availability probes, per-frame
directory/library work, extra metadata providers or network requests.

* **Image fallback:** `CGUIImage` resolves the XML fallback label and applies it
  on `FailedToAlloc()`. XML fallback chains are non-recursive. With no optional
  selection, existing default-to-generic folder icons remain. With selection,
  failure of both the optional entry and default-resource key can leave the image
  blank. A third generic fallback is outside this native string-texture contract.
  Existing row/studio text remains. Unrelated pack icons and add-on logos are
  excluded as substitutes.
* **Multiimage:** the supported legacy code-folder route has no image-control
  fallback guarantee. Empty, absent, inaccessible or disabled code folders can
  leave it blank. Flat provider fallback is outside this route's contract.

## Versioned audit

### Aura 2.1.1 / Stage 11 / Kodi Omega 21.3

The target uses `xbmc.gui 5.17.0`. Verified installed versions and retained
versioned sources establish this baseline:

| Component | Verified installed version | Unchanged manifest minimum |
| --- | --- | --- |
| Image Resource Select | 3.0.2 | 0.0.5 |
| Weather Icons - White | 0.0.6 | 0.0.6 |
| Movie Genre Icons - Transparent | 0.0.6 | 0.0.6 |
| Studio Icons - White | 0.0.34 | 0.0.25 |
| Skin Info Service | 2.0.2 | 2.0.0 |
| Embuary Helper | 2.0.8 | 2.0.8 |

**Live-branch correction.** Selection is wired into the live non-parent/no-art
`Object_BigPoster` group. Regression tests evaluate every ancestor visibility
condition, exclusive selected/default branches, explicit poster priority,
selected JPG and default-key fallback, unsupported metadata and native scope
exclusions. The old parent-only branch remains outside optional-pack consumption.

**B3 stale-preview correction.** The reported Action → Aura Fixture Genre case
retained the previous texture when both new keys were absent. Kodi 21.3 source
inspection identified an implicit 1ms crossfade for lazy/background textures with
a fallback. The correction sets `background="false"` on eight local genre/studio
textures: two live `Object_BigPoster`, four poster-view row images and two widget
images. Synchronous loading avoids that implicit crossfade. Fallback, geometry,
visibility and general/remote artwork loading policy are preserved. A cleared
preview with its row label is valid when both keys are absent.

**Source qualification.** The isolated candidate passed 173 focused checks and
130 XML parses. Toolkit syntax, manifest, path, package and type checks passed.
The full suite, official checker and kdk had the same signatures as Stage 10.
The Stage 10 Python distribution finding remains a separate release approval.

**Native qualification.** Kodi's official Omega repository installed all three
packs below on the disposable Flathub Kodi 21.3 pilot. Installed resource bytes
matched the reviewed ZIPs. Native testing covered keyboard, mouse, remote-style
focus, cancellation, reset, restart persistence and offline resource use. The
weather comparisons covered current and daily icons, a legacy path-only
selection and fallback for missing or disabled resources. Native genre and
studio comparisons verified the JPG and PNG lookup paths, bundled fallbacks and
clearing the preview when both genre images are absent.

### Official colored alternatives and attribution

The private Stage 11 `official/inventory.json` and `texture-index.json` retain
root `info.xml` metadata and archive-entry inventories:

| Team Kodi alternative | Version | Format | Textures in `resources/Textures.xbt` |
| --- | --- | --- | --- |
| `resource.images.weathericons.coloured` | 0.0.6 | PNG | 48 |
| `resource.images.moviegenreicons.coloured` | 0.0.8 | JPG | 56 |
| `resource.images.studios.coloured` | 0.0.24 | PNG | 7433 |

All three receipts declare **CC BY-SA 3.0 US**, supplied by **Team Kodi**.
The individual packages retain Team Kodi attribution for Weather Icons -
Coloured, Movie Genre Icons - Coloured and Studio Icons - Coloured. Kodi's
repository supplies the packs and their notices. The private evidence retains
package hashes, texture indexes and source references. [CC BY-SA 3.0 US](https://creativecommons.org/licenses/by-sa/3.0/us/)

Separate TV-network packs, TV-genre packs, music-genre packs, country flags,
weather fanart, ratings and other categories are deferred. Dependency floors,
manifest assets, provider boundaries and release scope remain unchanged.
