# Library overview

For **Aura 2.1.1 (`skin.aura`) on Kodi 21.3 Omega**. Open
**Settings → Skin settings → Miscellaneous → Library overview** to see a
snapshot of the current Kodi profile's video and music library. Counts use
Kodi's configured database and work with providers offline. Disconnected media
remain countable while their records remain in that database.

## Browse and refresh

Select a statistic row to browse its native Kodi library. Watched, unwatched
and in-progress figures are read-only and have no filtered browse action.

| Row | Browse destination | Count and display limits |
| --- | --- | --- |
| Movies | `videodb://movies/titles/` | Movie entities. Versions, files and sets are not separate counted entities. Grouping and native filters can change displayed rows. |
| Series with episodes | `videodb://tvshows/titles/` | Excludes empty series. Native browsing also follows the empty-series visibility setting and other display filters. |
| Episodes | `videodb://tvshows/titles/-1/-1/` | All shows and seasons, including specials. Native display filters apply. |
| Music videos | `videodb://musicvideos/titles/` | Native titles and display filters. |
| Album artists | No browse action | Explicit API album-artist membership can differ from the native artist display setting. |
| Albums | `musicdb://albums/` | Album releases, excluding single releases. Native display filters apply. |
| Songs | `musicdb://songs/` | All songs, including singles. Native display filters apply. |

**Recently added episodes** opens `videodb://recentlyaddedepisodes/` without a
count. Kodi caps this result using its configured recent-items limit. A browse
window's displayed row count can differ from the overview's entity total.
Native context actions and playback remain available inside browse windows.
The overview issues no playback or library-mutation commands.

Opening the overview or selecting **Refresh counts** takes a new snapshot.
Returning from native browsing can also trigger a new snapshot through window
onload. Playback, scans, cleans, removals and other library changes do not
update a page left open. Select Refresh after those operations.

Old figures clear when a batch starts. Status changes from `busy` to `ready`,
`partial`, `restricted` or `interrupted`. A Busy guard suppresses overlapping
requests. Leaving stops further calls between requests. An executing native
request has no adapter timeout or forced abort. There is no recurring timer,
event observer, polling loop or background daemon. Only transient window
properties are written. Settings, persistent caches and media records are
unchanged.

Back uses Kodi history. Browse actions use `ActivateWindow(...,return)`.
The settings entry is control **9618**, opening custom window **1142**
(`Custom_1142_LibraryOverview.xml`, native window **11142**). Statistic list
**50** and buttons **70** Refresh, **71** Back, **72** Recently added episodes
and **73** Library maintenance have keyboard and mouse navigation. Return to
Skin settings restores `CurrentFocus=9006`, then **9618**, after the existing
settings focus reset.
There is no new Home item, shortcut migration or settings toggle.

## Count definitions and limits

`resources/library_overview.py` uses local `xbmc.executeJSONRPC`. Each request
has `limits={"start":0,"end":1}`, no sort, no requested detail or artwork
properties, and no paging. Only a successful response's integer `limits.total`
is accepted. Zero displays as **0**. Missing, negative, non-integer, malformed
or JSON-RPC error totals display as **—**. Item-list length, `limits.end`,
HasContent and provider defaults are never count fallbacks. A successful
response can still conceal a Kodi database error.

| Entity | API and selection | Watched / unwatched | In progress |
| --- | --- | --- | --- |
| Movies | `VideoLibrary.GetMovies` | `playcount greaterthan "0"` / `playcount is "0"` | `inprogress true`, `value=""`, using native resume-bookmark membership. |
| Series with episodes | `VideoLibrary.GetTVShows`, AND `numepisodes greaterthan "0"` on every metric | Native complete / incomplete library-episode viewing rule. Incomplete includes never-started series. | Some but not all episodes watched, or no watched episodes with a positive episode resume position. |
| Episodes | `VideoLibrary.GetEpisodes`, all shows and seasons | Same playcount filters as movies. | Same bookmark rule at episode level. |
| Music videos | `VideoLibrary.GetMusicVideos` | Same playcount filters. | Unsupported by the audited 21.3 smart-playlist rules. Displays — without a query. |
| Album artists | `AudioLibrary.GetArtists`, `albumartistsonly=true`, `allroles=false` | Not requested | Not requested |
| Albums | `AudioLibrary.GetAlbums`, `includesingles=false` | Not requested | Not requested |
| Songs | `AudioLibrary.GetSongs`, `includesingles=true`, `singlesonly=false` | Not requested | Not requested |

Every filter leaf supplies `field`, `operator` and `value`. Kodi 21.3 requires
`value` even for boolean operator `true`. The three in-progress queries include
the required empty value, covered by a negative required-key regression control.

Watched and unwatched are independent queries and normally partition each
video entity's total. In progress overlaps those counts. Movie and episode
bookmarks can overlap watched, and incomplete series overlap unwatched. No
in-progress figure is subtracted from total or unwatched. Each percentage is
**that row's watched / total**, shown to one decimal place. Series percentages
use series counts. Empty or unavailable total/watched values hide the
percentage. A valid **0.0%** for a nonempty library remains visible.

Requests are separate observations without a database transaction. If watched
plus unwatched differs from total, both watch counts and the percentage are
suppressed. A subtotal exceeding a known total is suppressed. Errors and
inconsistencies produce `partial`. A consistent batch does not establish that
the library stayed unchanged throughout.

### Bounded cost and lock controls

One successful open or Refresh makes **18 sequential local calls**: four each
for movies, series and episodes, three for music videos, and three audio totals.
For these no-sort/no-XSP-limit requests, Kodi runs SQL `COUNT(1)` and applies SQL
page limits before returning entity rows. Counts can scan tables, joins and
aggregate views. Native item and thumbnail-loader setup can occur for the one
returned row. Large-library and remote-MySQL timing remain unqualified. Kodi's
configured database can itself be remote. The adapter creates no additional
connection and consults no media files, online metadata or provider databases.

Audited video methods apply source-lock filtering **after** SQL totals.
Consequently, when `System.HasLocks` is true and `System.IsMaster` is false,
the adapter refuses **all count queries**, clears old values and displays
`restricted`. This includes audio counts. Native browsing retains Kodi's own
authorization. The adapter never unlocks sources or infers access from a
profile name. Native lock/master and stale-value behavior remain pending.

## Versioned implementation and capability audit

The reviewed Kodi source is pinned to [21.3-Omega][core]. Provider entries
describe the reviewed versions and relevant routes. The overview does not use
their counts, start their services or change their settings and enrichment.
This is a bounded audit within the 32 reviewed runtime dependencies.

| Component/version | Reviewed implementation and capability | Overview use or limit |
| --- | --- | --- |
| Kodi **21.3 Omega** | Local video/audio JSON-RPC totals with one-row limits and native rule filters. | Sole count source. HasContent supplies booleans only. |
| Skin Info Service **2.0.2** | `lib/plugin/pathstats.py:get_path_statistics/handle_path_stats` enumerates video items with `Files.GetDirectory`, emitting `SkinInfo.PathStats.*` and a plugin item. TV has three categories. Movies/episodes prioritize resume over watched. Errors can retain initialized zeros. | Unsuitable for authoritative totals because of enumeration, ambiguous zeros and different overlap semantics. No audio equivalent established by this route. |
| Embuary Helper **2.0.8** | `resources/lib/plugin_content.py:getpathstats` enumerates directory items without a one-row limit, using a caller prefix, default `Stats`. Exceptions can leave zero or partial counts. Watched and in-progress can overlap. | No count use. Non-TV item counts do not establish a complete mixed-library total. Existing helpers remain unchanged. |
| TMDb Helper **5.4.16** | `resources/tmdbhelper/lib/api/kodi/rpc.py:KodiLibrary` enumerates typed native movie/show/season/episode metadata into cached lookup records, with 180-minute entries and empty-result fallbacks. | Existing ID/metadata lookup. No qualified aggregate count interface or new cache use. |
| Embuary Info **2.0.8** | `resources/lib/localdb.py:get_local_media/query_local_media` gets full sorted movie/show metadata lists with a local cache. | Existing enrichment/local matching. No bounded count or music-statistics use. |
| Skin Shortcuts **2.0.3** | `Items_Settings`, saved/native browse actions and widget/source selection infrastructure. | Existing navigation patterns reused. No saved-shortcut or generated Home changes. |
| Global Search **9.0.7** | Local Kodi library search and result browsing. | Local search only. Existing entry remains unchanged. Search results never supply overview totals. |

### Reviewed Kodi source

- [JSON-RPC video handlers][video-rpc] parse limits and rule filters and carry
  database totals through `HandleItems`. [FileItemHandler][items] publishes
  limits before page serialization. [Audio handlers][audio-rpc] pass parsed
  limits to the JSON database methods.
- [Video database][video-db] count/page paths are at lines 8183–8225,
  8317–8355, 8445–8483 and 9346–9401. Source-lock post-filtering is at
  8241–8245, 8371–8374, 8500–8503 and 9417–9419. The `tvshowcounts` view
  supplies native episode/watched semantics. `GetTVShows` calls ByWhere
  directly, requiring the overview's explicit nonempty-series filter. Its
  smart rule is distinct from `GetInProgressTvShowsNav`.
- [Smart-playlist rules][rules] define bookmark type 1 for movie/episode
  in-progress, the series episode/watch rule and NULL-inclusive zero playcount
  at 780–811, 1009–1012 and 1057–1065. The music-video field list at 479–498
  and boolean handler provide no music-video in-progress support.
- [Music database][music-db] performs SQL counts at 6626–6629, 7364–7368 and
  7809–7812, with page limits at 6732–6737, 7453–7458 and 7939–7944. Album
  release filtering is at 13658–13663.
- [LibraryGUIInfo][library-info] exposes HasContent and queue scanning state.
  [SystemGUIInfo][system-info] defines HasLocks and IsMaster at 541–542 and
  557–558. [RunScript][script] accepts a Python path and executes it
  asynchronously. The adapter uses
  `special://skin/resources/library_overview.py` without a script extension
  registration or default `xbmcaddon.Addon()` context. Stage 14 proposes
  a direct `xbmc.python` 3.0.1 API import to declare this skin-owned Python
  requirement; it does not add a script extension or change the adapter.

### Available and omitted capabilities

- No aggregate `VideoLibrary.GetStatistics` or `AudioLibrary.GetStatistics`
  method is established by the reviewed handlers.
- **Seasons:** `GetSeasons` uses per-show `GetSeasonsNav` without pushing limits
  through that JSON handler. No whole-library total or per-show fan-out.
- **Movie sets:** `GetMovieSets` obtains sets before limiting serialization.
  No bounded set total. Movie totals retain movie-entity semantics.
- **Recently added:** browse only. The configured cap in
  [VideoDatabase.cpp, lines 8573–8578][recent] prevents a whole-library total.
- **Music playback:** no played/unplayed, album watched percentage, resume or
  total play-event count. Song playcounts do not define video watched state.
  Album/artist playback aggregates and matching routes remain unqualified.
- **Available, not shown:** native song `playcount` and `lastplayed` fields
  and recently added/recently played music routes. The overview requests no
  song playback details and adds no recent-music entry.
- No JSON XSP browse URLs, provider counts, disk-size/duration sums,
  storage/source totals, online-only media, PVR inventory or filesystem
  availability checks.

## Optional library maintenance

Overview button **73** opens the separate optional maintenance screen **1143**
(`Custom_1143_LibraryMaintenance.xml`, native window **11143**). Opening either
screen starts no maintenance operation. Initial focus is the safe **Back**
control **80**, which remains available during operations and restricted sessions.

- **Update video/music library** dispatches `UpdateLibrary(video)` or
  `UpdateLibrary(music)`. Every operation and settings entry checks
  `!Library.IsScanning + [!System.HasLocks | System.IsMaster]` on both enable
  and click. An active library queue or a locked non-master session disables
  those entries. The scan guard prevents an update click from toggling an
  existing scan off.
- **Active-operation status** uses `Library.IsScanningVideo` and
  `Library.IsScanningMusic`, with an idle label from `!Library.IsScanning`
  and a lock warning. Queue state covers updating and cleaning. It supplies
  no phase, percentage, completion or success result.
- **Native settings and sources** open `MediaSettings` at `source.videos`,
  `source.music` or `library`. Native scans honor the existing source and
  scraper settings. They can access configured media and metadata services.
  The offline count qualification does not establish offline scan behavior.
- **Clean video/music library** opens native settings at
  `videolibrary.cleanup` or `musiclibrary.cleanup`. The owner selects Clean
  library there and responds to Kodi's confirmation. Cancelling that
  confirmation leaves the clean unstarted. Cancellation during an operation
  remains Kodi's native responsibility. The maintenance screen adds no
  direct clean, stop or cancel command.
- **Settings level and return focus:** the implementation preserves both.
  Native Clean visibility requires
  **Advanced or Expert**. At lower levels, only the Library category may be
  focused. The screen never raises the level or automatically selects Clean.
  Its default control has no forced-reset flag, allowing the originating
  control to retain focus on native settings return. Back to the overview
  explicitly restores button **73**. Stage 10B verified native source-window
  return, overview focus on Library maintenance and both native No paths.

### Native scan and clean semantics

[LibraryBuiltins.cpp][maintenance] implements `UpdateLibrary(video/music)` as
a start/**stop** toggle when already scanning. The implementation uses the
second argument for directory and third for userInitiated. VideoLibrary.Scan
and AudioLibrary.Scan dispatch it and return **ACK**. ACK does not establish
scan success or completion.

Clean guards against scanning, supports video content/path selection and
modal/user-initiated variants, and can return without cleaning when selected
paths are empty. Music clean uses its own queue. VideoLibrary.Clean and
AudioLibrary.Clean return ACK after dispatch. Both library queues include
cleaning jobs in scanning state. The overview's count adapter remains read-only.
Export and reset are not exposed.

Stage 10B qualification covers local operations on the authorized managed
fixture and the existing native configuration. It establishes no provider,
production, remote-library or general scraper qualification. The exact B
candidate passed the native operations listed below. Empty maintenance and
the final checkpoint test are still running, with no results claimed.

## Qualification and packaging status

- **PASS — exact A2 populated native run, Stage 10A:** verified counts changed
  from **5→7 movies**, **13→15 episodes**, **2→5 albums** and **3→7 songs**.
  Checks covered the sets/compilation fixture, watched and resume changes,
  synthetic movie removal, playback and physical Stop, and movie and album
  return focus. All providers were offline.
- **PASS — A3 completion, Stage 10A:** the empty library showed **0** for every
  supported count and hid every percentage. Unsupported music-video
  in-progress remained **—**. Mouse activation of Recently added episodes
  and return focus passed, as did physical-keyboard Refresh.
- A3 observed readiness was **2.208 seconds populated** and **3.287 seconds
  empty**. There were **zero classified TLS connections** in the tested A
  overview and browse window. These observations cover the tested fixtures
  and measured windows.
- **PASS — exact B candidate, Stage 10B measured results:** native Video and
  Music Update passed, with **one active video sample** and **two active music
  samples**, all four guarded update/clean controls disabled, and **3.782/3.121
  seconds** respectively from test action to observed completed fixture update.
  Both native No paths preserved library entries and files. Explicit native
  Yes removed the missing synthetic song and movie while preserving accessible
  media, including **22 compared file hashes** on the final video lane. Native
  source actions opened Videos and Music windows and returned, and overview
  focus returned to Library maintenance. Two prior video probes waited on
  Kodi's shared dialog XML after keyboard confirmation and did not count as
  passes. Final qualified video and music Yes used a physical click verified
  at the native confirmation.
- **Cumulative source evidence:** **156 focused checks**, **29 Stage 10 tests**
  and **130 XML parses**, with Toolkit source and typing passing. Official
  checker/full-suite diagnostics are inherited, with only the single kdk
  Python distribution policy warning.
  Source contracts cover the 18-call plan, filters and required keys,
  unavailable/zero values, arithmetic and overlap, inconsistent observations,
  exit/Busy cleanup, lock suppression, XML/script bindings, read-only actions,
  focus edges, settings return order and English fallback labels 31979–31989.
- **A3 static recheck:** candidate-specific color and typing findings were
  corrected. Version-specific Omega Toolkit typing passed after correction.
  No validation was rerun for this documentation update.
- **Remaining A limits:** lock/failure recovery, rapid Refresh and
  exit-during-batch behavior, broader focus/visual coverage and representative
  large-library cost remain pending.
- **Stage 14 private package proposal:** [Packaging](PACKAGING.md) records the
  inherited digest discrepancy, four retained notices, four exact campaign
  paths and current README.md rename. The pin is unchanged for the forthcoming
  **2.2.0 BETA** freeze (numeric manifest version `2.2.0`), whose build stays private.
  `2.1.90` remains the already qualified historical private version; its
  qualification does not transfer to 2.2.0. The exact adapter is the
  sole permitted runtime Python path; owner approval of the exact manifest, adapter
  distribution, rights, unofficial admission and publication remains separate. Tests
  and this document remain outside the payload. No adapter code changes or
  new native acceptance are supplied by the packaging repair.
- **Private-distribution review required:** one kdk unofficial Python policy
  warning flags the script in the skin. Its inclusion and execution need
  explicit review for private distribution. No official-repository package
  approval or release readiness is claimed. Validation and packaging gates
  remain open.

[core]: https://github.com/xbmc/xbmc/tree/21.3-Omega
[video-rpc]: https://github.com/xbmc/xbmc/blob/21.3-Omega/xbmc/interfaces/json-rpc/VideoLibrary.cpp
[audio-rpc]: https://github.com/xbmc/xbmc/blob/21.3-Omega/xbmc/interfaces/json-rpc/AudioLibrary.cpp
[items]: https://github.com/xbmc/xbmc/blob/21.3-Omega/xbmc/interfaces/json-rpc/FileItemHandler.cpp#L292-L303
[video-db]: https://github.com/xbmc/xbmc/blob/21.3-Omega/xbmc/video/VideoDatabase.cpp
[music-db]: https://github.com/xbmc/xbmc/blob/21.3-Omega/xbmc/music/MusicDatabase.cpp
[rules]: https://github.com/xbmc/xbmc/blob/21.3-Omega/xbmc/playlists/SmartPlayList.cpp
[library-info]: https://github.com/xbmc/xbmc/blob/21.3-Omega/xbmc/guilib/guiinfo/LibraryGUIInfo.cpp
[system-info]: https://github.com/xbmc/xbmc/blob/21.3-Omega/xbmc/guilib/guiinfo/SystemGUIInfo.cpp#L541-L558
[script]: https://github.com/xbmc/xbmc/blob/21.3-Omega/xbmc/interfaces/builtins/AddonBuiltins.cpp#L212-L281
[recent]: https://github.com/xbmc/xbmc/blob/21.3-Omega/xbmc/video/VideoDatabase.cpp#L8573-L8578
[maintenance]: https://github.com/xbmc/xbmc/blob/21.3-Omega/xbmc/interfaces/builtins/LibraryBuiltins.cpp
