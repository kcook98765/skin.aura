"""Stage 12B source contracts; no Kodi/provider execution or settings writes."""

from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
CATEGORY = "Integer.IsEqual(Window.Property(CurrentFocus),9009)"
ENABLED = "System.AddonIsEnabled(script.xbmcbackup)"
CONTEXT = "$EXP[Aura.Backup.Context]"
DESTINATION = "$EXP[Aura.Backup.Destination]"
PREPARING = "$EXP[Aura.Backup.Preparing]"
NORMAL = CATEGORY + " + !" + PREPARING
PROMPT = "Addon.SettingBool(script.xbmcbackup,always_prompt_restore_settings)"
RESTORE_GATE = PREPARING + " + " + DESTINATION + " + " + PROMPT
CLEAR = "ClearProperty(Aura.Backup.PrepareRestore)"


class BackupRestoreContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.settings = ET.parse(ROOT / "1080i/SkinSettings.xml").getroot()
        cls.labels = ET.parse(ROOT / "1080i/Includes_Labels.xml").getroot()
        cls.expressions = {n.get("name"): n.text for n in cls.labels.findall("expression")}
        cls.po = (ROOT / "language/resource.language.en_gb/strings.po").read_text()
        cls.entries = dict(re.findall(
            r'msgctxt "#(\d+)"\nmsgid "([^"\n]+)"\nmsgstr "[^"\n]+"', cls.po))

    def control(self, number):
        return self.settings.find(".//control[@id='%s']" % number)

    def actions(self, number):
        return [(n.get("condition"), n.text) for n in self.control(number).findall("onclick")]

    def test_ids_and_native_grouplist_navigation_preserved(self):
        ids = [n.get("id") for n in self.settings.findall(".//control[@id]")]
        self.assertEqual(len(ids), len(set(ids)))
        controls = self.control("9999").findall("control")
        normal = [n.get("id") for n in controls if n.findtext("visible") in (CATEGORY, NORMAL)]
        prep = [n.get("id") for n in controls if n.findtext("visible") in (CATEGORY, PREPARING)]
        self.assertEqual(normal, ["9903", "9901", "9902", "9905", None, "9904"])
        self.assertEqual(prep, ["9903", "9902", "9907", "9906", None, "9904"])
        self.assertIsNone(self.control("9908"))
        self.assertEqual(self.control("9009").findtext("onfocus"),
                         "SetProperty(CurrentFocus,$NUMBER[9009])")
        self.assertEqual(self.control("9000").findtext("onright"), "9999")
        self.assertEqual(self.control("9999").findtext("onleft"), "9000")
        self.assertEqual(self.settings.findtext("defaultcontrol"), "300")

    def test_configure_remains_single_immediately_accessible_entry(self):
        control = self.control("9903")
        self.assertEqual(control.findtext("visible"), CATEGORY)
        self.assertEqual(control.findtext("label"), "$LOCALIZE[31034]")
        self.assertIsNone(control.find("enable"))
        self.assertEqual(self.actions("9903"), [
            (ENABLED, "Addon.OpenSettings(script.xbmcbackup)"),
            ("!System.HasAddon(script.xbmcbackup)", "InstallAddon(script.xbmcbackup)"),
        ])

    def test_destination_uses_native_raw_settings_for_exact_provider_modes(self):
        # 1.7.3 resources/settings.xml: 0=remote_path, 1=remote_path_2, 2=Dropbox.
        # Do not rely on remoteConfigured(): upstream VFS normalizes blank to '/'.
        selection = "Addon.SettingInt(script.xbmcbackup,remote_selection)"
        self.assertEqual(self.expressions["Aura.Backup.Destination"],
                         "[Integer.IsEqual(" + selection + ",0) + "
                         "!String.IsEmpty(Addon.SettingStr(script.xbmcbackup,remote_path))] | "
                         "[Integer.IsEqual(" + selection + ",1) + "
                         "!String.IsEmpty(Addon.SettingStr(script.xbmcbackup,remote_path_2))] | "
                         "Integer.IsEqual(" + selection + ",2)")
        self.assertEqual(self.expressions["Aura.Backup.Context"], ENABLED + " + " + CATEGORY)
        self.assertEqual(self.expressions["Aura.Backup.Preparing"],
                         CONTEXT + " + String.IsEqual(Window.Property(Aura.Backup.PrepareRestore),true)")

    def test_manual_backup_guards_dispatch_and_routes_blank_destination_to_configure(self):
        self.assertEqual(self.control("9901").findtext("enable"), CONTEXT)
        self.assertEqual(self.actions("9901"), [
            (CONTEXT + " + " + DESTINATION, "RunScript(script.xbmcbackup,mode=backup)"),
            (CONTEXT + " + !" + DESTINATION, "Addon.OpenSettings(script.xbmcbackup)"),
        ])
        self.assertEqual(self.entries["31031"], "Run manual backup now")

    def test_persistent_prepare_cancel_toggle_uses_pre_click_state_without_focus_handoff(self):
        control = self.control("9902")
        self.assertEqual(control.findtext("visible"), CATEGORY)
        self.assertEqual(control.findtext("enable"), CONTEXT)
        self.assertEqual(control.findtext("label"), "$VAR[Aura_BackupRestoreActionLabel]")
        variable = self.labels.find("variable[@name='Aura_BackupRestoreActionLabel']")
        self.assertIsNotNone(variable)
        self.assertEqual([(n.get("condition"), n.text) for n in variable.findall("value")], [
            (PREPARING, "$LOCALIZE[31914]"),
            (None, "$LOCALIZE[31032]"),
        ])
        # Omega 21.3 GUIAction.cpp:65-84 collects matching actions before executing
        # any. Mutually exclusive PRE-CLICK conditions select exactly one action;
        # a property change must not trigger the opposite action on the same click.
        self.assertEqual(self.actions("9902"), [
            (CONTEXT + " + !" + PREPARING, "SetProperty(Aura.Backup.PrepareRestore,true)"),
            (PREPARING, CLEAR),
        ])
        self.assertEqual(self.entries["31032"], "Prepare restore")
        self.assertEqual(self.entries["31914"], "Cancel / return to Prepare restore")
        # No explicit focus navigation: the same visible control becomes Cancel
        # (and Prepare again), while Interface settings is a separate next row.
        self.assertFalse(any("SetFocus(" in (n.text or "")
                             for n in control.iter()))
        for tag in ("onup", "ondown", "onleft", "onright", "onfocus"):
            self.assertIsNone(control.find(tag))

    def test_active_aura_guard_opens_only_interface_with_live_prompt_and_destination(self):
        control = self.control("9907")
        self.assertEqual(control.findtext("visible"), PREPARING)
        self.assertEqual(control.findtext("label"), "$LOCALIZE[31913]")
        self.assertEqual(self.entries["31913"], "Open Kodi Interface settings")
        self.assertEqual(control.findtext("enable"), RESTORE_GATE)
        self.assertEqual(self.actions("9907"), [
            (RESTORE_GATE, "ActivateWindow(InterfaceSettings,lookandfeel.skin)")])
        # The active-Aura branch never restores or switches skins. The distinct
        # manual branch starts in Program add-ons only after selecting Estuary.
        for action in self.settings.findall(".//onclick"):
            self.assertNotIn("mode=restore", action.text or "")
        self.assertEqual(len(self.control("9907").findall("onclick")), 1)

    def test_window_local_state_cleared_on_other_categories_and_window_lifecycle(self):
        self.assertIn(CLEAR, [n.text for n in self.settings.findall("onload")])
        self.assertIn(CLEAR, [n.text for n in self.settings.findall("onunload")])
        for number in list(range(9001, 9009)) + [9010]:
            actions = [(n.get("condition"), n.text)
                       for n in self.control(str(number)).findall("onfocus")]
            self.assertEqual(actions, [
                (None, "SetProperty(CurrentFocus,$NUMBER[%s])" % number),
                (None, CLEAR),
            ])
        # No extra clear on the handoff or provider settings dialogs. Keep the
        # existing lifecycle/category clears and the deliberate Cancel action.
        clear_nodes = [n for n in self.settings.iter() if n.text == CLEAR]
        self.assertEqual(len(clear_nodes), 12)  # load/unload + 9 categories + Cancel

    def test_manual_inactive_branch_is_guidance_not_an_active_skin_dispatch(self):
        # Source-only ordered workflow model, not a Kodi/provider simulator.
        steps = self.entries["31916"]
        sequence = ("private destination", "enable Ask before restoring Kodi UI settings",
                    "deliberately switch to Estuary first", "Open Backup from Program add-ons",
                    "choose Restore and a trusted archive", "Restore Kodi UI Settings, select No",
                    "Select only Aura and Skin Shortcuts", "Restart Kodi while Estuary is active",
                    "then switch back to Aura")
        positions = [steps.index(step) for step in sequence]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("Master profile, same versions only", steps)
        self.assertIn("Never restore while Aura is active", self.entries["31065"])

    def test_short_localized_steps_and_notice_replace_each_other(self):
        for number, visible, label in (("9905", NORMAL, "31910"),
                                       ("9906", PREPARING, "31916")):
            control = self.control(number)
            self.assertEqual(control.get("type"), "textbox")
            self.assertEqual(control.findtext("visible"), visible)
            self.assertEqual(control.findtext("label"), "$LOCALIZE[%s]" % label)
            self.assertEqual(control.findtext("height"), "240")
            self.assertIsNone(control.find("onclick"))
        for phrase in ("private destination", "Backup General", "Ask before restoring Kodi UI settings",
                        "If hidden, raise Kodi's Settings level to Advanced or Expert",
                        "from a standard Kodi settings screen",
                        "switch to Estuary first", "Program add-ons", "choose Restore",
                        "trusted archive", "Restore Kodi UI Settings, select No",
                        "Select only Aura and Skin Shortcuts", "not an undo",
                        "Restart Kodi while Estuary is active", "switch back to Aura",
                        "Never restore while Aura is active", "saves active skin settings"):
            self.assertIn(phrase, self.entries["31916"])
        for phrase in ("blank local destination", "broad Add-on Data", "sensitive",
                       "install inventory/paths", "Old Skin Helper archives are not supported"):
            self.assertIn(phrase, self.entries["31910"])

    def test_reset_actions_and_separate_placement_unchanged_within_viewport(self):
        self.assertEqual(self.actions("9904"), [
            (None, "Skin.ResetSettings"), (None, "RunScript(script.skinshortcuts,type=resetall)")])
        self.assertEqual(self.control("9904").findtext("visible"), CATEGORY)
        self.assertEqual(self.control("9904").findtext("label"), "$LOCALIZE[31028]")
        separator = self.settings.find(".//control[@description='Destructive reset separator']")
        self.assertEqual(separator.findtext("visible"), CATEGORY)
        self.assertEqual(separator.findtext("label"), "$LOCALIZE[31508]")
        defs = ET.parse(ROOT / "1080i/Includes_Defs.xml").getroot()
        row_height = int(defs.findtext("include[@name='Defs_Settings_Button']/height"))
        self.assertLessEqual(4 * row_height + 240 + int(separator.findtext("height")), 720)
        self.assertEqual(self.control("9999").findtext("bottom"), "80")

    def test_no_provider_writes_adapters_or_parameterized_selection_paths(self):
        for number in ("9901", "9902", "9903", "9905", "9906", "9907"):
            source = ET.tostring(self.control(number), encoding="unicode").lower()
            for forbidden in ("skin.set", "skin.reset", "setsetting", "alarmclock(",
                              "advanced_editor", "advanced_copy_config", "sets=", "archive=",
                              "reloadskin", "notification(", "skin.estuary", ".py",
                              "quit(", "restartapp("):
                self.assertNotIn(forbidden, source)
            windows = [n.text for n in self.control(number).iter("onclick")
                       if "activatewindow" in (n.text or "").lower()]
            self.assertEqual(windows, ["ActivateWindow(InterfaceSettings,lookandfeel.skin)"]
                             if number == "9907" else [])
        for n in self.settings.findall(".//onclick"):
            if "script.xbmcbackup" in (n.text or ""):
                self.assertIn(n.text, {
                    "Addon.OpenSettings(script.xbmcbackup)", "InstallAddon(script.xbmcbackup)",
                    "RunScript(script.xbmcbackup,mode=backup)",
                })

    def test_english_ids_unique_and_changed_strings_have_matching_fallback(self):
        ids = re.findall(r'msgctxt "#(\d+)"', self.po)
        self.assertEqual(len(ids), len(set(ids)))
        for number in ("31032", "31065", "31910", "31913", "31914", "31916"):
            self.assertRegex(self.po, r'msgctxt "#' + number + r'"\nmsgid "([^"\n]+)"\nmsgstr "\1"')

    def test_docs_describe_native_provider_choices_privacy_and_recovery_limits(self):
        doc = (ROOT / "docs/BACKUP-RESTORE.md").read_text()
        for token in ("1.7.3", "Kodi Omega 21.3", "master profile",
                      "special://home/userdata/addon_data/skin.aura/",
                      "special://home/userdata/addon_data/script.skinshortcuts/",
                      "system_settings", "xbmcbackup.val", "inventory", "sensitive",
                      "Ask before restoring Kodi UI settings", "**No**", "not atomic",
                      "advancedsettings.xml", "partial", "normally", "invalid/unwritable",
                      "folder or ZIP", "local/Kodi VFS", "Dropbox", "Simple/Advanced",
                      "mode=backup", "mode=restore", "mode=launcher", "resource add-on binaries",
                      "Kodi Lab checkpoint is separate from a Backup archive"):
            self.assertIn(token, doc)
        self.assertIn("In Backup **General**, enable", doc)
        self.assertIn("If hidden, raise Kodi's **Settings level** to **Advanced**", doc)
        self.assertIn("or **Expert** from a standard Kodi settings screen", doc)
        for number in range(9901, 9908):
            self.assertIn("`%s`" % number, doc)
        self.assertIn("`9903 → 9901 → 9902 → 9904`", doc)
        self.assertIn("`9903 → 9902 → 9907 → 9904`", doc)
        for token in ("pre-click", "Aura_BackupRestoreActionLabel", "no SetFocus",
                       "`9908` is removed", "focus stays on `9902`"):
            self.assertIn(token, doc)
        # Keep the Kodi lifecycle explanation and actionable restore workflow;
        # source contracts do not establish native recovery results.
        for token in ("Active-Aura guard", "Manual inactive-Aura branch",
                      "ActivateWindow(InterfaceSettings,lookandfeel.skin)",
                      "Open Kodi Interface settings", "Program add-ons", "**Estuary**",
                      "same-version", "switch to **Estuary** there first",
                      "xbmc/application/ApplicationSkinHandling.cpp", "UnloadSkin", "SaveSettings",
                      "in-memory", "select only **Aura** and **Skin Shortcuts**",
                      "Restart Kodi while Estuary is active",
                      "not a runtime lock", "forced stop", "Python"):
            self.assertIn(token, doc)
        for forbidden in ("/home/kyle", "run-source-check", "authorized", "Stage 12",
                          "preliminary", "Codex", "github.com/robweber"):
            self.assertNotIn(forbidden, doc)


if __name__ == "__main__":
    unittest.main()
