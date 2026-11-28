# Library overview — Stage 10A (#50 under #30)

## Scope and source identity

Source/audit handoff for **Kodi 21.3 Omega**, Aura `skin.aura` **2.1.1**.
Starting HEAD was `c9d3f949535c74af601fe29b9389fa5ca4ec38d8`, on
`feature/omega-library-overview`, in the authorized Stage 10 worktree. During
implementation HEAD moved externally to
`9f8fe3122eeb212f57adc56668d822909f4f0dc1`; this agent did not commit, reset,
push, package, deploy or operate Kodi. The final handoff includes uncommitted
source after that checkpoint. Coordination owns source checkpointing and native
execution. No Stage 10B or maintenance implementation is authorized here.

Exact core excerpts audited: the supplied
`aura-library-stage10.ydq2N4Hm/kodi-21.3` directory. Provider sources are the
retained Stage 1 `official/source` copies, not a moving online branch or a
provider configuration. This document records source semantics, not measured
performance or acceptance on the restored Flathub profile.

## Entry, layout and navigation

**Settings → Skin settings → Miscellaneous → Library overview**, button
**9618**, opens `Custom_1142_LibraryOverview.xml` via `ActivateWindow(1142)`.
This follows the existing optional Airing calendar entry pattern. Existing
System information is hardware/system-focused; MediaSettings is a native
settings destination, not an existing aggregate overview. Neither is replaced.
There is no new Home item, shortcut migration or settings toggle.

The custom window's native numeric identity is **11142** (custom ID 1142 plus
10000). It uses Aura's existing background, fonts, colours and box textures.
Seven 80-pixel rows fit between y=260 and y=820; notes end before the controls
at y=970–1035. Existing English fallback localizations 31979–31989 describe
the legend, offline snapshot and missing figures. Other locales are unchanged.
Rendering, glyph fit and contrast still require native inspection.

Control **50** contains seven authored statistic rows. Clicking a video row
opens its native library, not a watched/in-progress subset:

| Row | Native destination | Matching/display caveat |
| --- | --- | --- |
| Movies | `videodb://movies/titles/` | Native watched/text/view filters and movie grouping can change displayed rows. Count is movie entities, not files, versions or sets. |
| Series with episodes | `videodb://tvshows/titles/` | Count excludes empty series; native titles additionally obey the user's empty-series visibility and other display filters. It is an actionable general browse view, not a claim that its displayed row count must equal the statistic. |
| Episodes | `videodb://tvshows/titles/-1/-1/` | Native all-series/all-season episode browse; display filters still apply. |
| Music videos | `videodb://musicvideos/titles/` | Native titles and display filters. |
| Album artists | None (`noop`) | Read-only: explicit API album-artist membership need not match the user's native artist display setting. |
| Albums | `musicdb://albums/` | Album releases, excluding single releases, plus native display filtering. |
| Songs | `musicdb://songs/` | All songs including singles, plus native display filtering. |

All browse actions use `ActivateWindow(...,return)`, never ReplaceWindow or
playback. Individual watch/resume figures are read-only: no filtered URL is
pretended to match them. JSON XSP directory URLs are **not implemented**.
Existing browsing, context actions and playback inside native library windows
are left to Kodi; the overview itself issues no playback or mutation command.

Buttons **70** Refresh counts, **71** Back, and **72** Recently added episodes
are mouse targets with a closed keyboard focus graph. The latter reuses
`videodb://recentlyaddedepisodes/`, as already used by Aura's TV shortcuts.
It has **no count**. Core `VideoDatabase.cpp:8573–8578` applies its configured
recent-items cap; that result's `limits.total` would not be a whole-library total.

Back uses Kodi history, not a forced Home jump. The overview has no `onback`
override and no `defaultcontrol always="true"`; native window state is intended
to retain row 50's selected item, or button 72, on return from browsing.
This retention is a native test gate, not proven by XML parsing. Returning to
SkinSettings explicitly restores `CurrentFocus=9006`, then focus **9618**, after
`Defs_Settings_OnLoad` has performed its existing topbar focus reset. Existing
settings controls and their actions are not rewritten. SkinSettings' existing
shortcut-build-on-unload behavior remains unchanged.

## Exact figure definitions

`resources/library_overview.py` executes built-in **local** `xbmc.executeJSONRPC`.
Only `limits.total` from a successful response is used. Every request uses
`limits={"start":0,"end":1}`, no sort, no requested detail/art properties and
no paging. A successful integer **0** remains `0`; missing, negative,
non-integer, malformed or JSON-RPC error totals become **—**. There is no
fallback to item-list length, `limits.end`, HasContent or a provider's default.
This detects API/shape errors, not errors that Kodi itself might conceal inside
an otherwise successful response.

| Entity | Method/selection | Watched and unwatched | In progress |
| --- | --- | --- | --- |
| Movies | `VideoLibrary.GetMovies` | `playcount greaterthan "0"` / `playcount is "0"` | `inprogress true`, `value=""`: native resume-bookmark membership. |
| Series with episodes | `VideoLibrary.GetTVShows`; **every** metric ANDs `numepisodes greaterthan "0"` | Native series playcount rule: complete / incomplete library episode viewing; incomplete is not synonymous with never started. Empty series excluded from numerator and denominator. | Native series smart-playlist rule: some but not all episodes watched, OR no watched episodes with a positive episode resume position. |
| Episodes | `VideoLibrary.GetEpisodes`, all shows/seasons | Same native playcount filters as movies | Same bookmark rule, at episode entity level. Specials are not excluded. |
| Music videos | `VideoLibrary.GetMusicVideos` | Same native playcount filters | **Unsupported** in the audited 21.3 smart-playlist rules; show —, never query it. |
| Album artists | `AudioLibrary.GetArtists`, `albumartistsonly=true`, `allroles=false` | Not requested | Not requested |
| Albums | `AudioLibrary.GetAlbums`, `includesingles=false` | Not requested | Not requested |
| Songs | `AudioLibrary.GetSongs`, `includesingles=true`, `singlesonly=false` | Not requested | Not requested |

All emitted filter leaves contain **field, operator and value**. Kodi 21.3
`List.Filter.Rule` requires `value` even for the boolean operator `true`.
Coordination's first native run reached the page but reported a partial
snapshot; its exact-schema feedback identified the previously missing empty
value on the three in-progress queries. That defect is corrected and has a
negative required-key regression control. Native rerun of the correction is
pending; the initial focused tests had not covered this schema requirement.

Video watched/unwatched are queried independently, not inferred from whether
the library exists. They partition an entity's total under normal stable Kodi
data. In progress is **not** a third disjoint bucket: movie/episode bookmarks
can overlap watched, and incomplete series overlap the unwatched series count.
It is never subtracted from total or unwatched. A series' percentage uses
series watched / series total, never episode counts; likewise each other video
row uses its own entity denominator. Percent is one decimal and hidden for
empty or unavailable totals/watched values. A valid 0% for a nonempty library
is displayed. Plain decimal numbers avoid formatted-zero/unavailable confusion.

Queries are separate observations, not a database transaction. If watched +
unwatched differs from total, both watch counts and percentage are suppressed.
Any subtotal greater than a known total is suppressed rather than clamped.
Errors/inconsistencies make status `partial`. Consistent results do not prove
the library stayed unchanged throughout the batch.

### Core evidence and bounded cost

* `LibraryGUIInfo.cpp`: HasContent answers booleans, not count labels.
  Its scanning conditions are queue state, not a count or completion receipt.
* `AddonBuiltins.cpp:212–281`: RunScript accepts a Python script URL. If the
  argument is not an add-on ID, `scriptpath=params[0]`, then ExecuteAsync uses
  that path. The adapter uses `special://skin/resources/library_overview.py`,
  avoiding a new script extension/manifest import and avoiding default
  `xbmcaddon.Addon()` context when invoked with no script add-on object.
* `VideoLibrary.cpp:29–83,143–185,241–295,324–368` parses limits into the
  database sort description and converts rule filters into XSP internally.
  `HandleItems:1147–1154` carries the database total even with a one-item page;
  `FileItemHandler.cpp:292–303` publishes limits before serializing the page.
* `VideoDatabase.cpp:8183–8225,8317–8355,8445–8483,9346–9401`: for the chosen
  no-sort/no-XSP-limit requests, SQL `COUNT(1)` is followed by SQL LIMIT. Thus
  this is not requesting a huge CFileItemList merely to count it. A count can
  still scan tables, joins and aggregate views; it is not constant-time SQL.
  Native item/thumbnail-loader setup can still occur for the one returned row.
* `SmartPlayList.cpp:780–811,1009–1012,1057–1065`: movie/episode in-progress
  checks bookmark type 1, series uses the episode/watch rule above, and the
  video zero-playcount rule includes NULL. The music-video field list at
  479–498 and boolean handler have no music-video in-progress support.
* `VideoDatabase.cpp:419–434`: native series counts come from the tvshowcounts
  view, not a Python episode summation. They follow Kodi's stored episode and
  watched-count semantics. `GetTvShowsNav:8311–8314` applies empty-show display
  preference; JSON-RPC `GetTVShows` calls ByWhere directly, hence our explicit
  nonempty filter. The overview's series smart rule is not a reimplementation
  of the separately authored `GetInProgressTvShowsNav:8589–8594` predicate.
* `AudioLibrary.cpp:GetArtists/GetAlbums/GetSongs` calls the JSON database
  methods with parsed limits. `MusicDatabase.cpp:6626–6629,7364–7368,7809–7812`
  performs SQL counts; `6732–6737,7453–7458,7939–7944` applies SQL page limits
  before returning entity rows. No Python enumeration is needed. Album release
  filtering follows `MusicDatabase.cpp:13658–13663`.

One successful open/Refresh batch makes **18 sequential local calls**: four
each for movies/series/episodes, three for music videos, and three audio totals.
There is no claim about elapsed time on a large or remote-MySQL Kodi library.
Native measurements must qualify that cost. The active profile's configured
Kodi database may itself be remote; the adapter does not create another
connection or consult media files, online metadata or provider databases.

### Profile and source-lock policy

Counts describe the current Kodi profile's database, not storage accessibility
or a filesystem inventory. Source-lock filtering occurs **after** SQL totals
in the audited video methods (`VideoDatabase.cpp:8241–8245,8371–8374,
8500–8503,9417–9419`). Therefore those totals cannot safely be advertised as
locked-source-filtered counts. `SystemGUIInfo.cpp:541–542,557–558` establishes
`System.HasLocks` and `System.IsMaster` semantics.

The adapter refuses **all count queries** when `System.HasLocks` is true and
`System.IsMaster` is false. It clears previous numbers and shows `restricted`;
native browsing still enforces Kodi's own authorization. This conservative
policy also suppresses audio counts in that session. It does not unlock
anything or infer permission from the current profile's name. Native testing
must verify the condition behavior and no stale aggregates in this branch.

## Reviewed provider/capability inventory

No overview query uses these providers, changes their settings, starts their
services or changes their existing Aura enrichment behavior.

| Retained provider/version | Audited capability | Disposition |
| --- | --- | --- |
| Skin Info Service **2.0.2** | `lib/plugin/pathstats.py:get_path_statistics/handle_path_stats`; Files.GetDirectory of all video items, playcount/resume plus TV episode properties; Home `SkinInfo.PathStats.*` and one plugin item. TV shows form three categories; movies/episodes prioritize resume over watched. Missing/error returns initialized zeros. | Rejected as an authoritative whole-library count: enumeration, ambiguous error zeros and incompatible partition/overlap semantics. No audio equivalent established by this route. |
| Embuary Helper **2.0.8** | `resources/lib/plugin_content.py:getpathstats`; Files.GetDirectory without a one-row limit, caller prefix (default Stats), counts episode/TV metadata and other items' playcount/resume. Broad exception handling leaves zero or partial accumulators. | Rejected for this snapshot. Its watched and in-progress can overlap; the non-TV item count is not a complete mixed-library entity total. Existing widgets/helpers unchanged. |
| TMDb Helper **5.4.16** | `resources/tmdbhelper/lib/api/kodi/rpc.py:KodiLibrary` enumerates typed native movie/show/season/episode metadata into cached lookup records; database caching uses 180-minute entries and empty-result fallbacks. | Useful existing ID/metadata lookup, not a vetted aggregate count interface. No new query or cache use. |
| Embuary Info **2.0.8** | `resources/lib/localdb.py:get_local_media/query_local_media` gets full sorted movie/show lists with metadata and local cache. | Existing enrichment/local matching, not a bounded count or music statistics source. No new use. |
| Skin Shortcuts **2.0.3** | Existing `Items_Settings` route into SkinSettings and existing saved/native browse actions; widget/source selection infrastructure. | Reuse navigation patterns only; no saved shortcut or generated Home changes. |

The existing Global Search entry/dependency and its browsing remain unchanged;
search results are not used as library totals. This is a bounded audit of the
relevant retained provider routes, not a claim to enumerate every capability
of all 32 reviewed runtime dependencies.

### Deliberately omitted / unsupported figures

* No invented `VideoLibrary.GetStatistics`, `AudioLibrary.GetStatistics` or
  aggregate library-count method: none is established by the audited handlers.
* **Seasons:** `VideoLibrary.GetSeasons:206–220` uses per-show GetSeasonsNav,
  then HandleFileItemList; limits are not pushed through that JSON handler.
  No whole-library season total or per-show query fan-out is implemented.
* **Movie sets:** `GetMovieSets:105–116` obtains sets before limiting the
  serialized result. No bounded aggregate set total is implemented. Movie
  entity totals are never relabeled as set totals.
* **Recently added:** navigation only, because the native result is capped;
  no count masquerades as a whole-library or time-period inventory.
* **Music playback:** no played/unplayed, album watched percentage, resume or
  total play-event count. Song playcounts are not video watched semantics;
  album/artist aggregate playback definitions and matching browse routes would
  need separate qualification. No music playback is started by this page.
* No provider-sourced counts, disk size/duration sums, storage/source totals,
  online-only media, PVR inventory or filesystem availability check.

## Scan/clean source audit only — no maintenance controls

`LibraryBuiltins.cpp:310–331` shows UpdateLibrary(video/music) is effectively
a start/**stop** toggle when already scanning; its implementation uses the
second argument for directory and third for userInitiated, despite the nearby
older parameter comment. `VideoLibrary.Scan:967–975` and
`AudioLibrary.Scan:1034–1042` dispatch this builtin and return **ACK**, not proof
that scanning succeeded or completed.

`LibraryBuiltins.cpp:38–108` guards clean against scanning, supports video
content/path selection and modal/user-initiated variants, and can return
without cleaning when selected paths are empty. Music clean uses its own
queue. `VideoLibrary.Clean:1003–1017` / `AudioLibrary.Clean:1066–1074` dispatch
builtins and return ACK. Queue scanning state also includes cleaning jobs
(`VideoLibraryQueue.cpp` / `MusicLibraryQueue.cpp`); a boolean alone is not a
phase/progress/success record. No scan, clean, cancel, export or reset action
is wired into this page or adapter. Stage 10B remains gated.

## Offline lifecycle and refresh

Open runs the adapter once, as does explicit Refresh. Returning from a native
browse window can invoke onload and take a new snapshot as well. Status is
`busy` during the batch, then `ready`, `partial`, `restricted` or `interrupted`.
Old numbers clear at the beginning. A window-local Busy guard and the Refresh
action condition suppress overlapping requests; concurrency/rapid-click
behavior still needs native verification. Leaving stops further calls between
requests, not an already executing native request. No API timeout, forced
abort, daemon, recurring timer, event observer or polling loop is added.

No internet is needed for these counts. Offline means database-known library
items remain countable even when their media storage is disconnected. Playback,
scans, cleans, removals or library changes while the page stays open do **not**
refresh this snapshot. Refresh after those operations. A page-bounded event
observer would require a separate proposal to Codex; none is implemented or
implicitly authorized. Only transient window properties are written, not
settings, JSON caches, a cache database or media records.

## Validation, packaging and native rerun handoff

**PASS:** `python3 -B -m unittest discover -s tools -p test_library_overview.py -v`
ran **21 tests** after the boolean-value correction. They cover the exact
18-call plan, count filters and required keys (including a failing negative
control), zero/unavailable, independent failures, arithmetic/empty percentage,
overlap, inconsistent observations, early exit, Busy cleanup, source-lock
suppression, exact property/XML/script bindings, read-only actions, focus
edges, settings return order and English fallback labels. They are source
contracts, not a JSON-RPC server, GUI implementation or SQL fixture simulation.
Earlier in this run the unchanged Stage 9 calendar suite passed **17** tests
and the media-information suite passed **35** tests.

**BLOCKED:** Toolkit Omega lane inspection/static validation under this role's
existing shell grants. The attempted installed-interpreter `stub-lanes`
command was denied before execution; no installed Python/platform/stub/mypy/
checker versions or metadata-cache provenance were observed. The loaded
development/validation/version-compatibility skills require the **same Omega
interpreter** for `stub-lanes` and subsequent `validate --branch omega --cache`
with the explicit installed cache. Coordination must run that lane and retain
all stages/warnings; no Nexus substitution, full-static PASS, package acceptance
or runtime acceptance is claimed here.

**Packaging pending (Codex):** the only new runtime paths are
`1080i/Custom_1142_LibraryOverview.xml` and `resources/library_overview.py`.
Modified runtime files are `1080i/SkinSettings.xml`,
`1080i/Includes_Labels.xml` and the English strings file. Both new paths need
explicit payload review/admission before an installer can include them.
`tools/runtime-files.txt`, package pins and `addon.xml` remain unchanged; no
alternate manifest is passed to the builder. Tests and this document stay
development-only. No installer, release artifact or source archive has been
prepared by this agent. New Python-in-skin packaging/checker considerations
belong to that pending review, not an automatic dependency/manifest change.

### Native inspection order / probes

Coordination reported that the initial native build reached the overview but
was partial. Inspect the **corrected** source first; that report is not native
acceptance of these final bytes. This agent neither controlled Kodi nor made
or published visual evidence in this source-only run.

1. **Fresh execution/schema:** verify loaded adapter bytes, active window
   **11142**, and the three in-progress requests with `value:""`. Probe
   `Window(11142).Property(Aura.Library.Status)` and `.Busy`; expect a bounded
   busy → ready transition on valid fixtures, with Busy cleared. Sample
   `.Progress` while busy (e.g. `Series.InProgress`); it clears on completion.
   Preserve any actual JSON-RPC error instead of explaining — as an empty DB.
2. **Bindings/zeros:** on that same window probe
   `Aura.Library.{Movies,Series,Episodes,MusicVideos,Artists,Albums,Songs}.`
   `{Total,Watched,Unwatched,InProgress,Percent}`. Video rows use all five;
   music displays Total only. Unsupported properties are —, empty percentages
   are `""`, valid zeros are `"0"`. Compare rendered static-list `ListItem.Label2`
   against the properties after Refresh, including without moving focus.
3. **Counts/fixtures:** independently qualify an empty library; unwatched,
   watched, partially resumed and watched-plus-resumed movies/episodes; a fully
   watched series, partially watched series, never-watched series with a
   resumed episode, empty series, specials, music videos, album artists,
   compilation artists, album releases, singles and songs. Confirm native SQL
   totals, not result-page length; compare current profile/shared DB policy.
4. **Locks/failures:** with separately authorized fixture/profile changes,
   verify locked non-master suppresses all queries and stale numbers, master
   behavior, an actual failed method, refresh after recovery, exit during a
   batch and rapid Refresh. Record partial/restricted/interrupted transitions,
   invocation count and CPU/time/memory with representative larger libraries.
5. **Focus/history:** enter through SkinSettings **9006 → 9618**. Check custom
   list **50**, selected row `CurrentItem`/label, buttons **70/71/72**, mouse,
   keyboard and physical Back. Browse each actionable row then Back: restore
   its originating statistic. Recently added returns to **72**. Back from the
   overview must restore SkinSettings `CurrentFocus=9006`, control **9618**,
   not Home/topbar. Repeat first/middle/last rows and busy/empty states.
6. **Visual/preservation:** confirm all text fits at 1080i, readable fallback
   glyphs, no clipped last row/footer, theme contrast and no focus trap. Check
   series native display filtering and the recent-items cap are not mistaken
   for a broken statistic. Confirm Home, shortcuts, provider enrichments and
   all previously qualified screens remain unchanged. Only after separately
   authorized native verification should coordination select owner evidence.

Overall handoff: **PARTIAL** — focused source contracts pass; Omega Toolkit
validation, corrected native fixture/performance/focus qualification and
packaging admission remain separate gates. No Stage 10B authorization follows.
