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
Before recovery, compare Kodi/add-on versions and installed resources with the
source installation. This is not a cross-platform recovery qualification.

**Every archive's `xbmcbackup.val` includes Kodi UI settings metadata
(`system_settings`), installed add-on inventory and directory paths**, even with
narrow file sets. These can contain sensitive configuration. Keep folders, ZIPs
and metadata private. Old Skin Helper archives are not supported.

## Prepare, then restore

1. Choose **Prepare restore**. The same row becomes **Cancel / return to Prepare
   restore** and keeps focus; Continue requires a separate navigation step.
   Configure Backup remains immediately available.
   In Backup **General**, enable **Ask before restoring Kodi UI settings**
   (off by default). If hidden, raise Kodi's **Settings level** to **Advanced**
   or **Expert** from a standard Kodi settings screen, then return to Backup.
2. **Continue to restore** is available only while that live preference is on
   and a destination is configured. Aura reads it; Aura never enables it for you.
3. Choose a trusted archive in Backup's native archive selector. At
   **Restore Kodi UI Settings**, select **No**.
4. In the native file-set multiselect, select only trusted desired sets, such as
   **Aura** and **Skin Shortcuts**. Inspect the archive's actual set names/scopes.
5. Restart using the provider's native prompt, or restart Kodi normally if you
   decline it. Review the restored Home menu, widgets, settings and assets.

**Cancel / return to Prepare restore** leaves preparation without starting the
provider. Early Cancel in the provider's archive selector stops before a restore
point is selected. Cancel in the set selector skips selected-file copying and
Kodi UI settings application **only with the opt-in prompt enabled and No
selected**, and only if no earlier advancedsettings.xml restore/restart action
was accepted. With the default false preference or Yes, metadata can still be
applied outside the set-selection guard. ZIP staging/extraction and other earlier
work may already have happened: cancellation is not atomic or an undo.

Blank local destinations are blocked before provider execution: manual backup
opens Configure; Continue remains unavailable. For destination type 0 the raw
`remote_path` must be nonempty; type 1 requires nonempty `remote_path_2`.
Explicit Dropbox selection (type 2) remains provider-managed. A nonempty but
invalid/unwritable destination still uses Backup's error handling; an error is
not a successful backup. Cancellation or write failure can leave partial folders
or ZIPs. Verify completion and archive integrity before relying on a backup.

## Provider capabilities

Backup 1.7.3 supports direct `mode=backup`, `mode=restore` and `mode=launcher`;
without a mode it offers its native chooser. Launcher actions include its
Advanced editor/default-copy and cloud authorization/removal. Aura exposes only
Configure, manual backup and the preparation-gated restore, not those launchers.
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
| `9907` | Separate Continue after `9902`; only `RunScript(script.xbmcbackup,mode=restore)` |
| `9905` / `9906` | Nonfocusable normal notice / preparation steps |
| `9904` | Separate destructive factory reset of Aura and Home menu; not recovery |

Right from category list `9000` enters action list `9999`; Left returns.
Normal action order: `9903 → 9901 → 9902 → 9904`. Preparation order:
`9903 → 9902 → 9907 → 9904` (disabled Continue is skipped). The notice and
destructive-action separator stay before reset. Provider dialogs retain native
navigation; returning leaves preparation available. Switching to another category
or closing/reopening Skin settings clears preparation. Configure stays a single
entry point in both views.

`9902` stays visible throughout category `9009`, with no SetFocus action: focus stays on `9902`
as Prepare becomes Cancel, and as Cancel returns to Prepare. The duplicate
`9908` is removed; focus never depends on moving to a previously hidden control.
`Aura_BackupRestoreActionLabel` in Includes_Labels.xml uses the existing preparing
expression to select localized Cancel (`31914`) or Prepare (`31032`). Kodi Omega
21.3 collects matching click actions before executing them, so the mutually
exclusive conditions use the **pre-click** preparing expression: Context plus
not Preparing sets the window-local property; Preparing clears it. Neither action
launches the provider. Continue (`9907`) retains the full live Preparing (enabled
Backup and current category), destination and opt-in prompt guards on both enable
and onclick; it is never the automatic focus target of the toggle.

A **Kodi Lab checkpoint is separate from a Backup archive**; it is not created
or restored by these Aura controls.
