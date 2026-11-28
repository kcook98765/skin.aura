# Resource packs

## Settings

Open **Settings → Skin settings → Resource packs**. Select **Weather icons**,
**Movie genre icons**, or **Studio icons**, then choose an installed pack.
Keyboard: category `9010`, Right to `9051`, Up/Down wrap through `9051`–`9053`,
Left returns to the category. Mouse uses the same buttons. The category order,
IDs and existing left-menu navigation are unchanged. The left list now reserves
80px for the footer, like the right list, instead of drawing the last category
under the status label. The nine-position highlight covers the nine visible
80px rows in the 720px viewport by design. No extra settings controls were introduced.
Native scrolling/highlight acceptance remains for Codex to record below.

| Row | Saved prefix | Selector type |
| --- | --- | --- |
| `9051` Weather icons | `weather.icons` | `resource.images.weathericons` |
| `9052` Movie genre icons | `aura.resource.moviegenres` | `resource.images.moviegenreicons` |
| `9053` Studio icons | `aura.resource.studios` | `resource.images.studios` |

Actions are `RunScript(script.image.resource.select,property=PREFIX&type=TYPE)`.
XML uses `&amp;`: property and type are one ampersand-separated script argument.
Selector 3.0.2 filters resource IDs with `startswith(type)`. It saves `.name`,
`.path=resource://ADDON_ID/`, and either `.ext` (including its leading dot) or
`.multi`. Root-level `info.xml` supplies format/subfolders, defaulting to
`png`/`false` if unreadable. **Skin default** (entry 0, Kodi string `15109`)
resets `.name`, `.path`, `.ext` and `.multi`. Cancel keeps all four values.
**Get more** opens the official image-resource repository and keeps the choice.
Installing an optional pack requires a separate deliberate user action. Aura
does not download/install packs automatically or add mandatory dependencies.
An absent/disabled selector disables these rows, not existing artwork.
The old MyWeather `9006` and weather menu actions still use `weather.icons`.
Empty path displays the true default even with a stale name, otherwise the
saved name is displayed, falling back to the path for old nameless choices.

## Target and versions

Target: **Kodi Omega 21.3 / xbmc.gui 5.17.0**. Owner-supplied installed baseline
and retained versioned sources identify:

| Component | Exact baseline version | Unchanged manifest minimum |
| --- | --- | --- |
| Image Resource Select | 3.0.2 | 0.0.5 |
| Weather Icons - White | 0.0.6 | 0.0.6 |
| Movie Genre Icons - Transparent | 0.0.6 | 0.0.6 |
| Studio Icons - White | 0.0.34 | 0.0.25 |
| Skin Info Service | 2.0.2 | 2.0.0 |
| Embuary Helper | 2.0.8 | 2.0.8 |

This source-only change does not independently inspect an installed Kodi.
Skin Info Service and Embuary Helper remain independent resource/metadata
providers. No provider settings, local/online enrichment gates, cast routes,
startup writes, runtime file, service or script are added or changed.

## Paths, formats and consumption inventory

All defaults remain unchanged before selection. Selected roots already ending
in `/` are used directly, otherwise exactly one `/` is appended. Known roots
thus yield `resource://ADDON_ID/Action.jpg`, not `...//Action.jpg`.
Resources stay local: Kodi maps `resource://` into the enabled add-on's resource
directory and, when present, `resources/Textures.xbt`. Never append that archive
name, `resources/`, or a URL-encoded/sluggified label to a selector root.

| Existing consumption site | Lookup and scope |
| --- | --- |
| `Includes_Weather.xml`, `Weather` current icon | Provider `Current.ConditionIcon` by default. Flat selection: `Current.FanartCode` + selector `.ext`, `.png` for old path-only settings. Dynamic fallback is `Current.ConditionIcon`. |
| Same file, `Weather_DailyForecast`, Day0–Day4 | Same construction with `DayN.FanartCode`, default and dynamic fallback `DayN.OutlookIcon`. All five instances share the parameterized include. |
| Same file, both existing multiimages | `.multi` uses code-named folders. An old path containing `animated` with absent `.ext` also retains this route. Explicit flat metadata overrides the legacy marker. Timing, 256×256 geometry and alignment remain unchanged. |
| `Includes_Widgets.xml`, `Widget_Items_Genres` | Optional movie pack only on native movie-genre rows. Otherwise original `Image_GenreIcons`, with original `DefaultGenres.png`. |
| `Includes_View_Posters.xml`, item and focused genre-row images | Same native scope. Original `DefaultGenre.png` before selection. Poster art controls are untouched. |
| `Includes_Object.xml`, `Object_BigPoster` live non-parent/no-art group (List view), selected genre image | Same native movie-genre scope and explicit `$PARAM[container]ListItem.Label`, selected root + label + `.ext`. Dynamic fallback is the transparent genre key. Without a supported selection the existing `$PARAM[variable]` / `DefaultAddonImages.png` image is unchanged; explicit poster/tvshow.poster/season.poster art keeps priority. |
| `Includes_Images.xml`, `Image_GenreIcons_Path`, `Image_GenreIcons`, `Image_Poster` | Legacy path and broad genre behavior are deliberately unchanged. `Image_Poster` does not consume the selected pack. |
| `Includes_Widgets.xml`, `Widget_Items_Studios` | Native movie/TV studio folder rows use the entire `ListItem.Label`. Other widget labels keep their legacy artwork. Original `DefaultStudios.png` before selection. |
| `Includes_View_Posters.xml`, item and focused studio-row images | Same studio scope and generic default. |
| `Includes_Object.xml`, same live non-parent/no-art group, selected studio image | Same native studio scope with explicit `$PARAM[container]ListItem.Label`, selected root + label + `.ext`. Dynamic fallback is the white studio key. Mutually exclusive selected images use the existing 80px icon border, aspect parameter, tint and diffuse mask; general/default image and explicit poster priority are preserved. |
| `Includes_Object.xml`, later parent-folder-only group | Stage 11 selection changes reverted here only. Legacy genre/studio images and `DefaultFolder.png` remain unchanged; their non-parent child conditions cannot pass this parent gate and are not selected-pack consumers. |
| `DialogVideoInfo.xml`, existing 161×109 studio image | Entire existing `ListItem.Studio`, not a helper/provider lookup or the first token of a combined name. Default and dynamic fallback use the original white resource path. Native actor controls are unchanged. |

Native genre qualification uses `videodb://movies/genres/` on the row's
`ListItem.FolderPath`, or a matching native genres container. Studio qualification
uses native `videodb://movies/studios/` or `videodb://tvshows/studios/` rows or
matching studio containers. Both require non-parent folders and either an empty
DBType or the corresponding `genre`/`studio` DBType, never movie/actor records.
Arbitrary plugin labels never opt into these new
row packs. TV genres, music genres and general library posters/portraits retain
their existing behavior, even when legacy paths mention `Genres`.

Movie genres and studios support **flat PNG/JPG** packs, qualified by selector
`.ext` and absent `.multi`. Unsupported metadata/subfolders keep the default.
Lookups use complete existing labels, including spaces and punctuation, not
split names or speculative normalization. Combined/unmatched studio names
remain text in the existing UI rather than showing an unrelated logo. Existing
borders, sizes, alignments, diffuse masks, tint and alpha handling are retained.
There is no layered default under transparent logos, and no new opaque backing.
Theme tint also applies to colored packs, as in the original icon controls.

## Offline, missing and disabled behavior

Enabled installed resources work offline, independently of metadata enrichment.
Kodi's `ResourceFile.cpp` rejects disabled or missing add-ons and disallowed
resource paths. Static selected textures fall back to the same original provider
icon (weather), transparent genre key, or white studio key when allocation fails.
Missing entries, wrong extensions, inaccessible files and disabled packs use
that native allocation-failure route, not asynchronous availability probes,
per-frame directory/library work, extra metadata providers or network requests.

**Two limits are intentional and must be tested natively:**

* `CGUIImage` has a resolved XML fallback, not recursive XML fallback chains.
  With no optional selection, existing default-to-generic folder icons remain.
  With selection, fallback is the original key in the default resource. If both
  optional and default entries fail, that image can be blank. A third generic
  fallback cannot be guaranteed with these native string textures. Stacking an
  old logo behind a transparent new logo would corrupt rendering, and probes
  are out of scope. Existing row/studio text is retained. No unrelated pack
  icon or add-on logo is substituted.
* Multiimage keeps the supported legacy code-folder route. No image-control
  fallback is claimed for multiimage: an empty, absent, inaccessible or disabled
  code folder can leave it blank. Flat provider fallback is not guessed for it.

### Stage 11 B3 stale-preview correction (Kodi 21.3)

The owner reports that Action → **Aura Fixture Genre** (absent in both packs)
changed the label and selection but left the previous Action texture
pixel-identical after 2.5s. The private originals are
`b-b3-unknown-anchor.png` and `b-b3-both-missing-settled.png`. Studio and known
genre fallback passed in that native run; this is not acceptance of the fix.

The owner-supplied exact Kodi 21.3 diagnosis identifies that
`CGUIImage::SetCrossFade` enables an implicit 1ms crossfade
for lazy/background textures with a nonempty fallback. `CGUIImage::Process`
can then retain the last image indefinitely when both the new image and its
fallback fail. Waiting longer is not a reliable way to clear that stale logo.
The two scoped local genre/studio textures in `Object_BigPoster`, four resource
row textures in `Includes_View_Posters.xml` (item and focused), and two in
`Includes_Widgets.xml` therefore explicitly use `background="false"`. This
disables lazy loading and avoids that implicit crossfade for these eight
controls only. Resource files are local, so synchronous loading is the narrow
trade-off; this is not a policy for remote or general artwork loading.

Selected texture + default-key fallback, visibility, geometry, diffuse masks
and tint remain unchanged. A row label with a cleared preview is acceptable
when both files are absent; there is still no third recursive fallback. Other
artwork consumers, explicit posters and native information controls remain
untouched. No helper, runtime path, dependency, probe or fallback graphic is
introduced. Native verification of clearing after this correction is pending;
source contracts and XML parsing cannot establish renderer behavior.

Pinned local Kodi 21.3 source evidence is in the private Stage 11 report's
`kodi-21.3/`: `GUIControlFactory.cpp` passes the texture attribute to
`CGUIInfoLabel`, `GUIInfoLabel.cpp:38–43` parses **both** label and fallback,
`:144–157` rebuilds them, and `GUIImage.cpp:105–114` applies the resolved
fallback on `FailedToAlloc()`. This is C++ behavior inspection, not merely XML
parse success. `ResourceFile.cpp:35–60` checks resource protocol, enabled add-on
and permissions. `ImageResource.cpp:36–69` permits PNG/JPG case-insensitively
and resolves `Textures.xbt`. The retained XBTF indexes contain lowercase keys,
while `XBTF.cpp:202–209` itself uses exact map lookup. Title-case lookup through
the complete xbt VFS/texture-bundle route still needs native qualification, not
an unsupported claim that XBTFReader lowercases every request. Aura does not
rewrite resource scheme/add-on IDs or promise case-insensitive loose-file lookup on Linux.
Keep canonical selector `resource://` IDs and correct loose-file names/permissions.

## Official alternatives and attribution

The private Stage 11 `official/inventory.json` and `texture-index.json` record
flat root `info.xml` and archive entries, not merely ZIP filenames:

| Team Kodi alternative | Version | Format | Textures in `resources/Textures.xbt` |
| --- | --- | --- | --- |
| `resource.images.weathericons.coloured` | 0.0.6 | PNG | 48 |
| `resource.images.moviegenreicons.coloured` | 0.0.8 | JPG | 56 |
| `resource.images.studios.coloured` | 0.0.24 | PNG | 7433 |

All three receipts declare **CC BY-SA 3.0 US**, supplied by **Team Kodi**.
Attribution: Team Kodi, the respective Weather Icons - Coloured, Movie Genre
Icons - Coloured and Studio Icons - Coloured packages, licensed under
<https://creativecommons.org/licenses/by-sa/3.0/us/>. These are locally audited
test candidates, not a claim of completed visual/native qualification. The ZIPs,
license receipts and texture inventories stay outside Aura in the private
Stage 11 report. No pack artwork or downloaded ZIP is redistributed by Aura.
Default resources retain their upstream attribution and licenses.

Separate TV-network packs, TV-genre packs, music-genre packs, country flags,
weather fanart, ratings and other categories are deferred. No dependency floor,
manifest asset list, provider boundary or release scope is broadened.

## Verification and native results

Source contracts cover arguments, navigation, slash/format expressions, all
consumers, fallback limitations, preserved geometry/artwork and native scope.
List-view regression tests evaluate all `Object_BigPoster` ancestor visibility
conditions for the supplied Action genre/folder/non-parent case, selected JPG
and transparent fallback, plus studio selection/white fallback. They check
exclusive rendering branches, explicit local poster priority, default and
unsupported-selection behavior, and TV/music/plugin genre exclusions. The old
tests only located texture nodes and did not detect the impossible parent gate.
XML parse is syntax evidence only. Omega Toolkit validation is permission-blocked
in this session, and no Kodi launch/deploy/recording is authorized.
The owner-supplied native focus receipt at
`/home/kyle/kodi-development/reports/aura-resources-stage11.9y5zPdTp/native-b-genre-probe.json`
is the defect report basis, not new runtime acceptance of this correction.

Earlier live-branch correction checks: `test_resource_packs.py` passed 16 tests
(including all XML parsing), `test_actor_art.py` passed 5, and
`test_media_information.py` passed 35.
The new live-branch regression failed before the correction. Supplementary
`test_documentation.py` has 4 passes and 2 unrelated baseline failures: it expects
manifest version `2.1.0` instead of existing `2.1.1` and older README candidate
wording. Those files and historical assertions are outside this fix.

The B3 source contract requires `background="false"` on exactly the eight
scoped resource textures, keeps their fallback and no explicit fadetime, and
checks unchanged general/explicit `Object_BigPoster` loading and native studio
info texture attributes. It failed on all eight textures before this correction.
After correction: `test_resource_packs.py` passes 17 tests (including parsing
all runtime XML), `test_actor_art.py` passes 5, and
`test_media_information.py` passes 35. `git diff --check` passes. The configured
Omega Toolkit interpreter's `stub-lanes` preflight is permission-blocked, so
version-specific Toolkit validation is incomplete; no alternate lane was used.
Kodi was not run, deployed to or recorded for this source-only B3 correction.

Codex native results (append independently):

* Stage 11A settings-gate receipt: owner reports confirmed, receipt reference: ___
* Runtime identity and installed versions: ___
* Resource category/footer, wrap, highlight, mouse/keyboard, modal row focus: ___
* Each pack/default/Cancel/Get more and four-field reset: ___
* Known matching keys, JPG, colored/transparent rendering, dimensions: ___
* Missing optional key, disabled pack, both missing, unmatched studio text: ___
* Weather provider current/Day0–Day4 fallback, legacy path-only and multi: ___
* TV/music/plugin genre exclusions, library poster/portrait and actor controls: ___
* Offline/default UI, provider independence and unchanged dependencies: ___
