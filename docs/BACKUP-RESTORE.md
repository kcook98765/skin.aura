# Backup / Restore

For Aura on Kodi Omega 21.3 with **Backup (`script.xbmcbackup`) 1.7.3**.
Open **Settings → Skin settings → Backup / Restore**. Configure a private,
writable destination outside the source trees, then review contents before
choosing **Run manual backup now**. Aura does not change Backup settings,
credentials, file selections or schedules. Existing preferences remain yours.
An installed but disabled Backup must be enabled in Kodi separately.

## Contents and privacy

For the qualified **master profile**, use Advanced-level Backup settings →
File Selection → **Advanced** → **Advanced Editor**, with two recursive sets:

| Set | Exact scope |
| --- | --- |
| Aura | `special://home/userdata/addon_data/skin.aura/` (including `settings.xml`) |
| Skin Shortcuts | `special://home/userdata/addon_data/script.skinshortcuts/` |

Check actual data paths for other profiles; the master-profile qualification
does not establish their recovery. **Simple → Add-on Data** instead copies
`special://home/userdata/addon_data/` recursively: it is broad, not Aura-only.
Review all other Simple selections. Advanced sets are stored by Backup in
`special://profile/addon_data/script.xbmcbackup/custom_paths.json`.

Retain custom backgrounds, icons and other external assets separately (or add
explicit asset sets). Saved references do not copy assets. Retain/install optional
resource add-on binaries separately; the two sets above do not include them.
The exact qualification envelope is the **master profile**, same-version Kodi
Omega **21.3** and Backup **1.7.3**, with matching Aura and Skin Shortcuts versions
at backup and recovery and the two recursive sets above. Compare installed resources with the source
installation. This is not a cross-version, cross-profile or cross-platform
recovery qualification; a successful copy is not proof of usable recovery.

**Every archive's `xbmcbackup.val` includes Kodi UI settings metadata
(`system_settings`), installed add-on inventory and directory paths**, even with
narrow file sets. These can contain sensitive configuration. Keep folders, ZIPs
and metadata private. Old Skin Helper archives are not supported.

## Prepare, then restore

**Never restore Aura while Aura is active.** Kodi keeps active skin preferences
in memory. In Kodi 21.3, `xbmc/application/ApplicationSkinHandling.cpp`'s
`UnloadSkin` calls `SaveSettings`: unloading the active skin saves its current
in-memory preferences to its settings file. Restoring different bytes to disk
does not replace that active state, so a later normal unload/shutdown can
overwrite the restored `skin.aura/settings.xml`.

### Active-Aura guard

1. Choose **Prepare restore**. The same row becomes **Cancel / return to Prepare
   restore** and keeps focus; opening Interface settings takes a separate
   navigation step. Configure Backup remains immediately available: set a private,
   writable destination and the two narrow sets above.
   In Backup **General**, enable **Ask before restoring Kodi UI settings**
   (off by default). If hidden, raise Kodi's **Settings level** to **Advanced**
   or **Expert** from a standard Kodi settings screen, then return to Backup.
2. **Open Kodi Interface settings** is available only while that live preference is on
   and a destination is configured. Aura reads it; Aura never enables it for you.
   This opens only standard Kodi Interface skin settings using
   `ActivateWindow(InterfaceSettings,lookandfeel.skin)`; it does not start Backup
   or change the active skin. Deliberately switch to **Estuary** there first.

### Manual inactive-Aura branch

3. With **Estuary** active, open **Backup** from **Program add-ons**, choose
   **Restore**, then a trusted archive in Backup's native archive selector. At
   **Restore Kodi UI Settings**, select **No**.
4. In the native file-set multiselect, select only **Aura** and **Skin Shortcuts**.
   Inspect the trusted archive's actual set names/scopes; do not select broad
   Add-on Data or other sets for this narrow recovery.
5. Restart Kodi while Estuary is active, using the provider's native prompt or
   restarting normally if you decline it. Only after restarting, switch back to
   **Aura** in Kodi Interface settings. Review the restored Home menu, widgets,
   settings and assets.

The active-Aura guard and the manual inactive-Aura branch are separate: the
handoff is not a runtime lock on Backup's independent UI and does not enforce
later selections. Recheck the private destination and prompt before restoring.
Do not use provider direct restore from active Aura, an automatic skin switch,
Python adapters, a forced stop or preferences mutation as a workaround. No skin
or provider preferences, schedules, credentials or selections are mutated by
the guided restore controls; the user makes the native choices deliberately.
The separate destructive reset remains unchanged and is not part of recovery.

**Cancel / return to Prepare restore** leaves preparation without starting the
provider. Early Cancel in the provider's archive selector stops before a restore
point is selected. Cancel in the set selector skips selected-file copying and
Kodi UI settings application **only with the opt-in prompt enabled and No
selected**, and only if no earlier advancedsettings.xml restore/restart action
was accepted. With the default false preference or Yes, metadata can still be
applied outside the set-selection guard. ZIP staging/extraction and other earlier
work may already have happened: cancellation is not atomic or an undo.

Blank local destinations are blocked before provider execution: manual backup
opens Configure; the Interface settings handoff remains unavailable. For destination type 0 the raw
`remote_path` must be nonempty; type 1 requires nonempty `remote_path_2`.
Explicit Dropbox selection (type 2) remains provider-managed. A nonempty but
invalid/unwritable destination still uses Backup's error handling; an error is
not a successful backup. Cancellation or write failure can leave partial folders
or ZIPs. Verify completion and archive integrity before relying on a backup.

## Provider capabilities

Backup 1.7.3 supports direct `mode=backup`, `mode=restore` and `mode=launcher`;
without a mode it offers its native chooser. Launcher actions include its
Advanced editor/default-copy and cloud authorization/removal. Aura exposes only
Configure, native manual backup and the preparation-gated Interface settings
handoff, not direct restore or those launchers. The manual restore branch uses
Backup's native chooser from Program add-ons with Estuary already active.
Backup supports native timestamped **folder or ZIP** archives, local/Kodi VFS
destinations, **Simple/Advanced** selection and native archive/set selection.
**Dropbox** is the supported upstream cloud option, not an Aura-tested cloud
integration. Do not assume other archive formats or cloud providers are supported.
Aura supplies neither `archive=` nor `sets=` and does not bypass the UI Settings
confirmation. See 1.7.3's `default.py`, `resources/settings.xml`,
`resources/data/default_files.json`, `resources/lib/backup.py` and
`resources/lib/guisettings.py` for these provider behaviours.

## Controls and navigation

| ID | Purpose |
| --- | --- |
| `9009` | Backup / Restore category |
| `9903` | Configure Backup destination and contents (install only if absent) |
| `9901` | Run manual backup now; blank local destination opens Configure |
| `9902` | Persistent Prepare / Cancel toggle; sets or clears window-local preparation state |
| `9907` | Open Kodi Interface settings after `9902`; only `ActivateWindow(InterfaceSettings,lookandfeel.skin)` |
| `9905` / `9906` | Nonfocusable normal notice / preparation steps |
| `9904` | Separate destructive factory reset of Aura and Home menu; not recovery |

Right from category list `9000` enters action list `9999`; Left returns.
Normal action order: `9903 → 9901 → 9902 → 9904`. Preparation order:
`9903 → 9902 → 9907 → 9904` (disabled Interface settings handoff is skipped). The notice and
destructive-action separator stay before reset. Provider dialogs retain native
navigation; returning from Configure leaves preparation available. The handoff
does not explicitly clear preparation; exiting Skin settings or switching to
another category clears it through existing window/category handling (as does
Cancel). Reopening starts unprepared. Configure stays a single entry point in
both views.

`9902` stays visible throughout category `9009`, with no SetFocus action: focus stays on `9902`
as Prepare becomes Cancel, and as Cancel returns to Prepare. The duplicate
`9908` is removed; focus never depends on moving to a previously hidden control.
`Aura_BackupRestoreActionLabel` in Includes_Labels.xml uses the existing preparing
expression to select localized Cancel (`31914`) or Prepare (`31032`). Kodi Omega
21.3 collects matching click actions before executing them, so the mutually
exclusive conditions use the **pre-click** preparing expression: Context plus
not Preparing sets the window-local property; Preparing clears it. Neither action
launches the provider. The Interface settings handoff (`9907`) retains the full live Preparing (enabled
Backup and current category), destination and opt-in prompt guards on both enable
and onclick; it is never the automatic focus target of the toggle.

A **Kodi Lab checkpoint is separate from a Backup archive**; it is not created
or restored by these Aura controls.
