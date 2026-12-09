# Aura for Kodi Omega

![Aura Omega](fanart.jpg)

**Aura 2.2.2 BETA** continues [jurialmunkey’s original Aura skin](https://github.com/jurialmunkey/skin.aura) for Kodi 21 Omega. It keeps Aura’s horizontal Home menu, customizable widgets and remote-friendly layout.

**Kodi Forum:** [Project discussion](https://forum.kodi.tv/showthread.php?tid=389836) for community questions and feedback.

## 2.2.2 release

Open **Info** on a movie in your Kodi library and move across the top action row to **Versions** or **Extras**. **Versions** groups alternate cuts or encodes under one movie; **Extras** holds bonus clips. Either opens Kodi's native manager, where you can add an item or select one and choose **Play**. Versions also lets you set the default cut. These actions are hidden in kiosk mode. The older file-based Special Features row is separate and is not migrated.

This release also restores Video Info navigation past a retired row, updates the PVR channel-number label, and makes filename-based playback badges follow the video actually playing. [Movie Info guide](docs/MEDIA-INFORMATION.md)

## Earlier 2.2.1 release

This update replaces the Aura icon and default splash with original artwork,
documents the inherited Roboto change without affecting rendering, and fills
missing US English labels. Aura 2.2.0 BETA is retired from public downloads.
See [artwork provenance and build notes](docs/ORIGINAL-BRANDING-221.md) and the
[exact release source](https://github.com/kcook98765/skin.aura/tree/v2.2.1-omega-beta).

**Updating from 2.2.1?** Back up your Aura and Skin Shortcuts settings, switch to Estuary, update Aura, then switch back. Your movie versions and extras are managed by Kodi’s library, not by a new Aura setting.

## Install or update

**Use [kcook-lab-repo](https://github.com/kcook98765/kcook-lab-repo#readme)** for installation and future updates.

1. In Kodi, open **Settings → File manager → Add source**. Enter `https://kcook98765.github.io/kcook-lab-repo/` and name the source **kcook-lab-repo**.
2. Open **Settings → Add-ons → Install from zip file**. Select the source and install [**repository.ai.kodi-0.1.1.zip**](https://kcook98765.github.io/kcook-lab-repo/repository.ai.kodi-0.1.1.zip). If Kodi prompts for **Unknown sources**, read its warning before continuing. Skip these two steps if you already have the repository.
3. Open **Install from repository → kcook-lab-repo → Look and feel → Skin → Aura**. Install or update to 2.2.2 and let Kodi resolve its dependencies. Activate Aura in **Settings → Interface → Skin**.

For a manual installation, download [skin.aura-2.2.2.zip](https://kcook98765.github.io/kcook-lab-repo/packages/skin.aura/skin.aura-2.2.2.zip) and use Kodi’s **Install from zip file**. The [release notes and checksum](https://github.com/kcook98765/kcook-lab-repo/releases/tag/aura-omega-2.2.2-beta) identify the installer. GitHub’s automatically generated source archive is for browsing and building source.

**Upgrading from 2.1.1 ALPHA?** Make a private Aura and Skin Shortcuts backup. Switch to **Estuary**, restart Kodi, and install the update with Estuary active. Switch back to Aura, restart and check your menus, widgets and settings. Reselect any widgets still pointing to retired providers. [Alpha release record](https://github.com/kcook98765/kcook-lab-repo/releases/tag/aura-omega-2.1.1-alpha)

## What’s new

- [Search your local library by category](docs/GLOBAL-SEARCH.md) across movies, shows, episodes, people and music.
- [Customize Home](docs/LOCAL-LIBRARY-WIDGETS.md) with clearer widget categories, grouped recently added episodes and **Next Up (Favourites)**.
- [Add Discover to Home](docs/ONLINE-DISCOVERY.md) for optional Trending and Popular movie and TV lists, plus Upcoming Movies.
- Browse [cast, directors and crew](docs/PERSON-EXPLORATION.md) and expanded [movie, show, episode and music information](docs/MEDIA-INFORMATION.md).
- View [airing schedules for matched local TV series](docs/AIRING-CALENDAR.md), inspect [Library Overview and native maintenance options](docs/LIBRARY-OVERVIEW.md), and choose [weather, movie-genre and studio icon packs](docs/RESOURCE-PACKS.md).

## Online features

Automatic online metadata enrichment is **off by default** on a fresh installation. Discover and deliberate online details or calendar actions may contact their providers. Local browsing and playback work offline. OMDb is optional and uses a key you configure in Skin Info Service. Discover entries may have no playable source, and calendar listings show schedules. If a Discover row stays empty after reconnecting, wait briefly and use **Reload skin**. [Online feature guide](docs/ONLINE-DISCOVERY.md)

## Backup and restore

**Switch to Estuary before restoring. Keep Estuary active through the Kodi restart, then switch back to Aura.**

Use Backup 1.7.3 and select only **Aura** and **Skin Shortcuts**. Decline restoring Kodi UI settings. Keep the archive and its metadata private, and back up custom external assets separately. See [Backup and Restore](docs/BACKUP-RESTORE.md) for setup, tested scope and recovery steps.

## Dependencies and compatibility

Kodi’s official add-on repository supplies the required helpers and default artwork packs. These include Skin Shortcuts for Home customization, Global Search, TMDb Helper and Skin Info Service for provider-backed views, and Backup for manual archives. The skin declares the Kodi GUI 5.17.0 and Python 3.0.1 APIs. [Dependency declarations](addon.xml)

This unofficial Beta was tested on **Kodi 21.3 Omega on Linux amd64** with the documented test profiles. The Versions and Extras menus, playback, Video Info focus and the movie/music-video playback overlays were checked in disposable Kodi. The PVR label change passed source checks and has not been tested with a live backend. Other Linux builds, Windows, Android and Shield have separate coverage limits. Automatic artwork-derived colours, broader online schedules and extended online music are deferred. [Compatibility details](docs/COMPATIBILITY.md)

## Credits and help

Aura was created by **jurialmunkey** with its original contributors. **kcook98765** maintains this independent Omega continuation. Omega development uses Kodi Lab, OpenCode and AI-assisted tooling. Preserve the [original license](LICENSE.txt) and the [separate third-party credits and terms](THIRD-PARTY-NOTICES.txt).

For problems, include your Kodi version, platform and steps in [GitHub Issues](https://github.com/kcook98765/skin.aura/issues). Remove private details from screenshots and logs.

[Original upstream Aura discussion](https://forum.kodi.tv/showthread.php?tid=328558) · [Kodi Lab development background](https://forum.kodi.tv/showthread.php?tid=388999)
