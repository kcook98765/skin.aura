# Backup / Restore — Stage 12A

Source-only candidate for Aura 2.1.1 / Kodi Omega 21.3, based on accepted Stage 11
`1f22e47c769bf189f430b6816fbfb14c1e9a7265`, branch
`feature/omega-backup-restore`. No new runtime path, dependency, manifest entry,
settings migration, settings writes or automatic scheduling. Existing users keep
all Backup preferences, including any schedule they already enabled.

## Configure, then back up

Open **Settings → Skin settings → Backup / Restore**. Configure Backup destination
and contents first. Use a private writable destination outside the selected source
trees; do not use a public share or published media folder. Aura opens provider
settings without choosing a destination, changing selections or enabling jobs.
The explicit InstallAddon fallback applies only when Backup is absent; an
installed but disabled provider must be enabled separately in Kodi.

* **Standard / Simple:** explicitly enable **Add-on Data** for Aura and Skin
  Shortcuts. This is broad: Backup 1.7.3 selects
  `special://home/userdata/addon_data/` recursively, including other add-ons'
  potentially sensitive data. Review the other Simple selections too: this is
  not an Aura-only preset. Compression is optional (default false), so output
  can be a timestamped folder rather than a ZIP.
* **Advanced:** in Backup settings → File Selection, expose Advanced-level
  settings if necessary, choose **Advanced** (`backup_selection_type=1`), then
  **Advanced Editor**. Create recursive sets rooted at the actual Aura and
  Skin Shortcuts data directories (normally
  `special://home/userdata/addon_data/skin.aura/` and
  `special://home/userdata/addon_data/script.skinshortcuts/`). Check the active
  profile's actual paths rather than assuming the master profile. Aura's settings
  file is `settings.xml` within its data directory. Add separate sets for custom
  backgrounds, icons and other external assets; saved references do not copy
  those assets. Backup stores custom sets in
  `special://profile/addon_data/script.xbmcbackup/custom_paths.json`.

There is deliberately no extra Advanced editor shortcut. The provider settings
gate its editor on Advanced mode. Its launcher action opens the editor without
that gate, but does not switch `backup_selection_type`; editing sets in Simple
mode would not make the next backup use them. Aura does not switch modes or copy
defaults on the user's behalf.

Run **Run manual backup now** only after reviewing destination and contents.
This dispatches the provider's explicit backup mode, not its mode chooser. If no
destination is configured, 1.7.3 reports that and opens settings; that is not a
successful archive. Source tests do not establish write success or recovery.

## Archive privacy and preliminary restore limits

Even narrow Advanced sets are **not a skin-only or sanitized archive**.
`resources/lib/backup.py::_createValidationFile` writes `xbmcbackup.val` with
`system_settings` from expert-level `Settings.GetSettings`, installed add-on
metadata and directory paths, independently of selected file sets. Treat folders,
ZIPs and their metadata as private; they may contain credentials, network paths
and unrelated configuration. Never publish an archive as visual review evidence.
Old Skin Helper archives are not supported by this route.

Stage A preserves Restore (`9902`) unchanged. **Do not exercise Restore as a
cancel-only safety test.** Backup 1.7.3 defaults
`always_prompt_restore_settings=false`: `restoreSettings` is initially true.
With the preference enabled it asks whether to restore Kodi settings, but those
settings are applied outside the file-set multiselect guard. Canceling that
multiselect can therefore still apply `system_settings`. The earlier
advancedsettings.xml path can also copy a file and arrange restart/resume.
This is not a guaranteed skin-only restore, and Cancel is not a no-write contract.
Stage 12B's reinforced runtime warning and restore work are deferred until a
native manual backup has passed and the next scope is authorized.

## Exact native-driver controls (future authorized lane)

Category `9009` retains its onfocus action
`SetProperty(CurrentFocus,$NUMBER[9009])`. Existing grouplist navigation remains:
Right from category list `9000` enters `9999`; Left returns to `9000`. First
visible action is now `9903`; vertical action order is `9903 → 9901 → 9902 → 9904`.
The nonfocusable notice and separator precede reset. No new focus or window action
is added. Native focus retention, disabled-row skipping and layout remain untested.

| ID | Label / exact action |
| --- | --- |
| `9903` | Configure Backup destination and contents: `Addon.OpenSettings(script.xbmcbackup)` when `System.AddonIsEnabled(script.xbmcbackup)`; `InstallAddon(script.xbmcbackup)` only when `!System.HasAddon(script.xbmcbackup)` |
| `9901` | Run manual backup now: `RunScript(script.xbmcbackup,mode=backup)`; enabled only with Backup enabled |
| `9902` | Existing Restore skin settings: `RunScript(script.xbmcbackup,mode=restore)`; enabled only with Backup enabled; unchanged in Stage A |
| `9905` | Nonfocusable setup/privacy notice, localized string `31910` |
| `9904` | Factory reset Aura and home menu (destructive): `Skin.ResetSettings`, then `RunScript(script.skinshortcuts,type=resetall)`; existing destructive actions unchanged — do not invoke for backup verification |

The separate nonfocusable destructive-action heading uses string `31508`.
Four 80px buttons + 240px notice + 64px separator reserve 624px in the 720px
right-list viewport; actual text wrapping and focus still require native review.

## Evidence boundary and separate Kodi Lab checkpoints

Provider audit reads the retained official **1.7.3** source only:
`/home/kyle/kodi-development/reports/aura-dependency-stage1-20261127/official/source/script.xbmcbackup/`.
Relevant files: `default.py`, `resources/settings.xml`,
`resources/data/default_files.json`, `resources/lib/advanced_editor.py`,
`resources/lib/backup.py` and `resources/lib/guisettings.py`.

Source contracts: `tools/test_backup_restore.py`; authorized local check:
`bash /home/kyle/kodi-development/reports/aura-backup-stage12/run-source-check.sh`.
Toolkit development and validation skills were loaded; Codex runs the additional
version-specific Omega Toolkit checks separately. No Toolkit result or native
acceptance is claimed by these stdlib source tests.

No Kodi operations are authorized in this source lane. In a separately authorized
managed lane, acquire exclusive use and preserve a named Kodi Lab checkpoint
before testing. A **Kodi Lab checkpoint is separate from a Backup archive**.
First verify settings-first entry, notice readability, cancellation of provider
settings, preserved old preferences and a completed manual backup to a private
test destination; inspect archive contents and retain private evidence. Only
after that passes may Stage 12B be considered. Restore/reset testing needs its own
explicit scope and recoverable Lab checkpoint, not reliance on the untested
archive. No external Kodi or production release is part of either source check.
