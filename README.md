# Aura for Kodi Omega (21.x)

![Aura for Kodi Omega — branded skin fanart](fanart.jpg)

**Aura 2.1.1 ALPHA — current public release, unofficial continuation.**
**2.2.0 BETA is forthcoming and remains a private build.**

Aura brings [jurialmunkey's original skin](https://github.com/jurialmunkey/skin.aura)
to Kodi Omega, retaining its horizontal Home menu, multiple widgets, rounded
styling and remote-first navigation. Mouse and touch are supported where possible.
It is in regular use, but is not finished or comprehensively tested.

**The current public release is still 2.1.1 ALPHA.** The upcoming functionality
below is later development, not a description of that frozen download. Current
source freezes **2.2.0 BETA** (Kodi numeric version **`2.2.0`**). Its build remains
private pending owner approval of the exact manifest, Python adapter distribution,
rights, unofficial admission and publication. **`2.1.90` remains the already
qualified historical private version** for PRIVATE Stage 14; that qualification
does not transfer to 2.2.0. This is not an officially validated release.

- [Source and issues](https://github.com/kcook98765/skin.aura)
- [Recommended repository and installation guide](https://github.com/kcook98765/kcook-lab-repo#readme)
- [Download Aura 2.1.1 ALPHA](https://kcook98765.github.io/kcook-lab-repo/packages/skin.aura/skin.aura-2.1.1.zip)
- [Original Aura discussion](https://forum.kodi.tv/showthread.php?tid=328558)
- [Kodi Lab developer discussion](https://forum.kodi.tv/showthread.php?tid=388999)

## Install the published alpha

**Keep Estuary installed as your recovery skin.** To leave Aura, use
**Settings → Interface → Skin → Estuary**. The ID remains `skin.aura`: this
continuation replaces an existing Aura installation, not a side-by-side skin.
Save and test a private backup before changing a valued configuration.

### Recommended: kcook-lab-repo

1. Open **Settings → File manager → Add source**.
2. Enter `https://kcook98765.github.io/kcook-lab-repo/` and name it `kcook-lab-repo`.
3. Open **Settings → Add-ons → Install from zip file**, select that source and
   install **`repository.ai.kodi-0.1.1.zip`** from its root. Enable **Unknown
   sources** under **Settings → System → Add-ons** only if prompted, and read
   Kodi's warning.
4. Choose **Install from repository → kcook-lab-repo → Look and feel → Skin →
   Aura → Install**. If the repository is already installed, start here.
5. Let Kodi resolve declared dependencies from the **official Kodi add-on
   repository**, then select Aura in **Settings → Interface → Skin**.

The repository display name is **kcook-lab-repo**; its ID remains
`repository.ai.kodi`. The existing 0.1.1 installer is sufficient. See the linked
repository README for its installation instructions and Omega catalogue.

### Alternative: direct ZIP

Download [skin.aura-2.1.1.zip](https://kcook98765.github.io/kcook-lab-repo/packages/skin.aura/skin.aura-2.1.1.zip),
make it accessible to Kodi, then use **Settings → Add-ons → Install from zip
file**. Let Kodi resolve official dependencies and select Aura in Interface
settings. This is a manual install; the repository is preferred for updates.
GitHub's automatically generated *Source code (zip)* is not the installer.

**Release package SHA-256:**
`a5dc17aadfc5f14ed4807a2c16d55e23e3dd5fb5320fb9eb93885d3a0cbddb92`

The published package is frozen at source commit
[`bf4f74a2a0d4b80670213f0b6fdb8728b33dd5ab`](https://github.com/kcook98765/skin.aura/commit/bf4f74a2a0d4b80670213f0b6fdb8728b33dd5ab).
Later README/source changes do not modify its ZIP or source audit. The earlier
[2.1.0 ALPHA](https://github.com/kcook98765/kcook-lab-repo/releases/tag/aura-omega-2.1.0-alpha)
remains historical reference.

## What the 2.1.1 alpha provides

The Omega continuation preserves Aura's appearance, customisable Home menus and
Skin Shortcuts widget editing, movie/TV/music views, and supported helper
integrations. Native Omega settings, colour selection, favourites, video
management and seek-display paths replace obsolete interfaces. The predefined
palette is not legacy automatic artwork-derived colouring.

2.1.1 fixes route-dependent episode cast artwork: **TV list → series → season →
episodes → Video Info** could repeat a season poster for different people, while
Continue Watching showed portraits. Focused source regressions passed; native
acceptance of that corrected bad library route was stopped at the owner's request.
This is not comprehensive functional acceptance.

Old Skin Helper/CherryPy installation instructions no longer apply. Saved
widgets pointing to discontinued providers need manual source reselection in
the Home menu/widget editor; settings migration is not guaranteed.

## Upcoming 2.2.0 BETA: not in the frozen alpha

These features have scoped campaign evidence on disposable **Flathub Kodi 21.3
Omega on Linux**, not blanket platform or release acceptance. Details and limits
are in the linked guides. Stage 14 qualified native installation and the upgrade
from the published alpha on that runtime using private build 2.1.90. The 2.2.0
package has its own focused readback.

| Area | How to use it / boundaries |
| --- | --- |
| [Scoped local search](docs/GLOBAL-SEARCH.md) | In video/music library menus choose **Search by category**. Video offers Movies, TV shows, Episodes, Actors (movie and TV), movie Directors and Music videos; music offers Artists, Albums and Songs. Ordinary Search keeps your Global Search preferences. This is library search, not online or native PVR guide search. |
| [Local widgets](docs/LOCAL-LIBRARY-WIDGETS.md) | Choose **Recently Added Episodes (Grouped)** for show-aware rows, or filtered **Next Up (Favourites)** for the next unwatched episode of eligible favourite library shows. Fully watched/missing shows are skipped by Next Up. Grouped ordering follows show addition dates, not every new episode's date. |
| Curated widget pickers | Browse Continue Watching & Next Up, Recently Added Video, Movies, TV Shows & Episodes, Local Recommendations, Music, Live TV & Recordings, Library & Sources, Playlists and Add-ons. Existing saved assignments/defaults are preserved; choices are not automatically assigned. |
| [Discover (Online)](docs/ONLINE-DISCOVERY.md) | Add an optional blank Home shortcut from **Common → Discover (Online)**, then explicitly assign widgets under **Online Discovery (TMDb)**. All five routes are **Trending Movies**, **Trending TV Shows**, **Popular Movies**, **Popular TV Shows** and **Upcoming Movies**. Press Down from Discover to reach widgets; Select on the anchor itself is inert. |
| [Actors, directors and crew](docs/PERSON-EXPLORATION.md) | Native Cast Select retains local appearances. Explicit online person/cast-and-crew actions offer profiles and filmography for supported identified subjects, including movie directors/writers. Broader local crew filmography and same-name disambiguation are not guaranteed. |
| [Movie, TV, episode and music information](docs/MEDIA-INFORMATION.md) | Native library information and playback remain core-owned; explicit online details complement them. Music album/artist/song information uses Kodi's available metadata, not a new music discovery service. |
| [Optional TV library calendar](docs/AIRING-CALENDAR.md) | Open **Airing calendar** in Skin settings, or add the optional Common shortcut. Seven days, Today, Tomorrow and weekday filters show schedules for strictly ID-matched local series. Info previews a scheduled episode; Select opens the library series. |
| [Library overview and maintenance](docs/LIBRARY-OVERVIEW.md) | **Skin settings → Miscellaneous → Library overview** shows local video/music counts; Refresh takes a snapshot. Library maintenance offers native update/settings/source routes, with Clean selected and confirmed in Kodi's native settings. Opening a screen does not scan or clean. |
| [Resource packs](docs/RESOURCE-PACKS.md) | **Skin settings → Resource packs** selects weather, movie-genre or studio packs. Skin default resets; Cancel preserves. Get more opens the official image-resource repository. Optional packs are not installed automatically. |
| [Manual Backup / Restore](docs/BACKUP-RESTORE.md) | Configure Backup, deliberately run a manual backup and verify recovery. Selective restoration was tested in the narrow envelope below; installing Backup alone creates no archive. |

### Online use, privacy and recovery from an outage

Local Kodi library metadata and stored/list-item ratings are the baseline.
**Online metadata enrichment (optional) is off by default** under **Skin settings
→ Library**. Ratings display choices do not fetch missing scores; Votes is a
separate display choice. Extra ratings, awards and art depend on coverage.
Rotten Tomatoes critics (Tomatometer) and audience (Popcornmeter) are distinct;
either may be absent. OMDb is **optional**: supply your own legitimate key in
Skin Info Service provider settings only if you want its data. Aura provisions
no credentials and guarantees no provider access.

Default-off enrichment does not make all helpers offline. Explicit online
Discover, person/details and calendar actions need the **Internet** when usable
cached data is absent, even while automatic enrichment is off. Providers handle
network requests, artwork, accounts, caches and preferences. Public Discover
browsing needs no personal TMDb/Trakt login; optional account features remain
provider-managed. Do not share keys, private settings, logs or archives.

If a Discover row stays empty after reconnecting, let provider backoff expire
(the reviewed TMDb Helper/request combination uses **15 seconds** for connection
errors), then choose **Reload skin**, inline or from the Power menu. This reloads
the whole skin and respects provider caches; it is not a cache-busting retry.
An empty row can also mean no results. Local widgets remain independent.
Catalogue titles may have **no playable source**. Upcoming Movies is a regional
theatrical-release list, not a streaming availability promise.

Calendar entries are **schedules, not proof an episode is in Kodi or playable**.
Dates follow the process's local time zone and provider cache; no exact broadcast
hour/country/network guarantee is made. Use **Retry schedule** after reconnecting
or crossing midnight; it retains normal freshness rules. This calendar is not
the Live TV/PVR EPG and does not replace a backend's channel guide or recordings.

### Safe, selective restoration — Estuary before and through restart

**Never restore Aura while Aura is active. Switch to Estuary BEFORE restoring,
remain in Estuary THROUGH the Kodi restart, and only THEN switch back to Aura.**
An active skin can save in-memory preferences over restored files.

The tested scope is **Backup 1.7.3**, the **master profile**, same-version
**Kodi Omega 21.3**, matching Aura/Skin Shortcuts versions at backup and recovery,
and two recursive Advanced file sets:

- **Aura:** `special://home/userdata/addon_data/skin.aura/` (including `settings.xml`).
- **Skin Shortcuts:** `special://home/userdata/addon_data/script.skinshortcuts/`.

Simple **Add-on Data** is broad, not Aura-only. Keep custom external assets and
optional resource binaries separately; saved references do not copy them. Other
profiles, versions, platforms, cloud destinations and broad restore scopes are
not qualified by this test.

1. In **Skin settings → Backup / Restore**, configure a private writable
   destination and the two sets, then run and verify a manual backup.
2. Enable Backup's **Ask before restoring Kodi UI settings** (Advanced/Expert;
   off by default). **Prepare restore** exposes a guarded Interface-settings
   handoff; it does not restore or automatically switch skins.
3. Switch to **Estuary**, open **Program add-ons → Backup → Restore**, choose a
   trusted archive, answer **No** to **Restore Kodi UI Settings**, and select
   **only Aura and Skin Shortcuts** in the native set selector.
4. **Restart with Estuary still active**, then switch back to **Aura** and check
   menus, widgets, settings and assets. Test recovery before relying on it.

Every archive's `xbmcbackup.val` contains Kodi UI settings metadata, add-on
inventory and paths even with narrow sets. **Keep archives, folders and metadata
private, outside Git, source packages and public evidence.** Cancellation is not
atomic or an undo; failed backups can leave partial output. Old Skin Helper
archives are not supported. See the full guide for guards and cancellation limits.

## Dependencies and compatibility limits

[`addon.xml`](addon.xml) is authoritative for **current source**, not the frozen
2.1.1 package. Kodi provides GUI API **5.17.0** and, in the private 2.2.0
manifest, Python API **3.0.1** for the one-shot local overview adapter. This API
floor is not a claim about a particular embedded Python interpreter version.

Retained third-party helpers are Skin Shortcuts, Global Search, Image Resource
Select, Embuary Info, Embuary Helper, TheMovieDb Helper, Skin Info Service and
Backup (minimum **1.7.3**). Required default resources remain White Weather Icons,
Transparent Movie Genre Icons and White Studio Icons. Let the official Kodi
repository resolve their dependencies; do not substitute obsolete helper ZIPs.
Backup is an installation dependency, but running it is optional and manual.

- **Target:** Kodi **21.3 Omega**. Kodi 19 Matrix, 20 Nexus and 22 Piers are not
  claimed compatible. `<platform>all</platform>` is metadata, not testing evidence.
- Scoped native campaign evidence is Linux/Flathub 21.3; Windows, Android,
  macOS, iOS/tvOS, LibreELEC/CoreELEC and other builds/devices are not qualified
  by it. Mouse/touch, playback/OSD variants, games and migrations lack full coverage.
- PVR windows retain native channel/EPG/recording actions. Connected PVR/backend
  operation was outside the campaign fixture and is not established by calendar,
  search or ordinary video playback tests.
- Large libraries, remote MySQL, locked profiles and broad recovery scenarios
  retain documented limits. Overview counts do not prove media-file availability;
  native scans can contact configured media/scrapers.
- Automatic artwork-derived colours, broader online schedules and expanded
  music features remain **deferred**, not promised upcoming release contents.
- Bundled legacy screenshots are not current Omega acceptance evidence and do
  not meet official repository dimensions. Candidate screenshot embeds await
  owner review. This is an unofficial continuation, not official-repository approval.

## Development and feedback

Report reproducible issues with Kodi version, platform, steps and expected/actual
results via [GitHub Issues](https://github.com/kcook98765/skin.aura/issues).
Redact private information. The original Aura forum link is retained from the
original manifest; automated forum access is blocked, not evidence the thread
is missing. The separate Kodi Lab thread discusses developer tooling.

Internal development uses **Kodi Lab**, **OpenCode** and **AI-assisted development**
with the Kodi Agent Toolkit for source review, regression work and separately authorized
disposable Kodi qualification. AI output and static passes are not owner or
functional acceptance. See [Development](docs/DEVELOPMENT.md),
[Testing](docs/TESTING.md), [Compatibility](docs/COMPATIBILITY.md) and
[Packaging](docs/PACKAGING.md). Historical stage results describe their exact
scope, not a later release. The owner must separately approve the exact
manifest, Python adapter distribution, rights, unofficial admission and publication.

## Original credits and licensing

**Original Aura:** [jurialmunkey](https://github.com/jurialmunkey/skin.aura) and the
original contributors. This is an **unofficial**, independently maintained
continuation by **kcook98765**, not a release by the original developer.

The original [license](LICENSE.txt) and Creative Commons
Attribution-NonCommercial-ShareAlike 4.0 notices remain. Fonts, icons,
photographs, flags and other materials have separate terms. **Known
redistribution permission questions remain unresolved**, including inherited
fonts and artwork. Attribution and disclosure do not grant missing permissions.
Publication does not resolve them. See [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt)
and the [license review](docs/THIRD-PARTY-LICENSE-REVIEW.md).
