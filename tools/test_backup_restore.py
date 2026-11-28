"""Stage 12A source contracts only; no Kodi/provider execution or settings writes."""

from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
VISIBLE = "Integer.IsEqual(Window.Property(CurrentFocus),9009)"
ENABLED = "System.AddonIsEnabled(script.xbmcbackup)"


class BackupRestoreContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.settings = ET.parse(ROOT / "1080i/SkinSettings.xml").getroot()
        cls.po = (ROOT / "language/resource.language.en_gb/strings.po").read_text()
        cls.entries = dict(re.findall(
            r'msgctxt "#(\d+)"\nmsgid "([^"\n]+)"\nmsgstr "[^"\n]+"', cls.po))

    def control(self, number):
        return self.settings.find(".//control[@id='%s']" % number)

    def test_configure_first_and_existing_ids_with_native_navigation(self):
        ids = [n.get("id") for n in self.settings.findall(".//control[@id]")]
        self.assertEqual(len(ids), len(set(ids)))
        controls = [n for n in self.control("9999").findall("control")
                    if n.findtext("visible") == VISIBLE]
        self.assertEqual([n.get("id") for n in controls],
                         ["9903", "9901", "9902", "9905", None, "9904"])
        self.assertEqual(self.control("9009").findtext("onfocus"),
                         "SetProperty(CurrentFocus,$NUMBER[9009])")
        self.assertIsNone(self.control("9009").find("onright"))
        self.assertEqual(self.control("9000").findtext("onright"), "9999")
        self.assertEqual(self.control("9999").findtext("onleft"), "9000")
        self.assertEqual(self.control("9999").findtext("bottom"), "80")
        self.assertEqual(self.settings.findtext("defaultcontrol"), "300")
        for control in controls:
            for tag in ("onup", "ondown", "onleft", "onright", "onfocus"):
                self.assertIsNone(control.find(tag))

    def test_settings_only_explicit_install_when_absent(self):
        control = self.control("9903")
        self.assertEqual(control.get("type"), "button")
        self.assertEqual(control.findtext("label"), "$LOCALIZE[31034]")
        self.assertEqual(control.findtext("include"), "Defs_Settings_Button")
        self.assertIsNone(control.find("enable"))
        self.assertEqual([(n.get("condition"), n.text) for n in control.findall("onclick")], [
            (ENABLED, "Addon.OpenSettings(script.xbmcbackup)"),
            ("!System.HasAddon(script.xbmcbackup)", "InstallAddon(script.xbmcbackup)"),
        ])

    def test_manual_backup_is_explicit_not_a_mode_chooser(self):
        control = self.control("9901")
        self.assertEqual(control.findtext("label"), "$LOCALIZE[31031]")
        self.assertEqual(control.findtext("enable"), ENABLED)
        self.assertEqual([(n.attrib, n.text) for n in control.findall("onclick")],
                         [({}, "RunScript(script.xbmcbackup,mode=backup)")])
        self.assertEqual(self.entries["31031"], "Run manual backup now")
        self.assertIn("destination and contents", self.entries["31034"])
        self.assertIn("Folder or ZIP", self.entries["31064"])

    def test_stage_a_restore_control_and_label_unchanged(self):
        control = self.control("9902")
        self.assertEqual(control.attrib, {"type": "button", "id": "9902", "description": "Restore"})
        self.assertEqual([(n.tag, n.attrib, n.text) for n in control], [
            ("visible", {}, VISIBLE), ("include", {}, "Defs_Settings_Button"),
            ("label", {}, "$LOCALIZE[31032]"), ("enable", {}, ENABLED),
            ("onclick", {}, "RunScript(script.xbmcbackup,mode=restore)"),
        ])
        self.assertEqual(self.entries["31032"], "Restore skin settings")
        self.assertEqual(self.entries["31065"],
                         "Restore your skin settings$COMMA shortcuts$COMMA and widgets from a backup file.")

    def test_notice_describes_narrow_and_broad_choices_and_metadata_privacy(self):
        notice = self.control("9905")
        self.assertEqual(notice.get("type"), "textbox")
        self.assertEqual(notice.findtext("label"), "$LOCALIZE[31910]")
        self.assertEqual(notice.findtext("visible"), VISIBLE)
        self.assertIsNone(notice.find("onclick"))
        text = self.entries["31910"]
        for phrase in ("private destination first", "Advanced sets for Aura and Skin Shortcuts",
                       "broad Add-on Data in Simple mode", "custom asset folders",
                       "Kodi settings metadata even with narrow file sets", "Keep backups private",
                       "Old Skin Helper archives are not supported"):
            self.assertIn(phrase, text)
        self.assertEqual(text.count("[CR]"), 3)

    def test_reset_actions_unchanged_but_visually_separated_within_viewport(self):
        control = self.control("9904")
        self.assertEqual(control.findtext("label"), "$LOCALIZE[31028]")
        self.assertEqual([(n.attrib, n.text) for n in control.findall("onclick")], [
            ({}, "Skin.ResetSettings"), ({}, "RunScript(script.skinshortcuts,type=resetall)"),
        ])
        self.assertIn("destructive", self.entries["31028"])
        separator = self.settings.find(".//control[@description='Destructive reset separator']")
        self.assertEqual(separator.get("type"), "label")
        self.assertEqual(separator.findtext("visible"), VISIBLE)
        self.assertEqual(separator.findtext("label"), "$LOCALIZE[31508]")
        self.assertEqual(self.entries["31508"], "Destructive action - not a backup or restore")
        self.assertIsNone(separator.find("onclick"))
        defs = ET.parse(ROOT / "1080i/Includes_Defs.xml").getroot()
        row_height = int(defs.findtext("include[@name='Defs_Settings_Button']/height"))
        self.assertLessEqual(4 * row_height + int(self.control("9905").findtext("height"))
                             + int(separator.findtext("height")), 720)

    def test_no_new_provider_shortcut_setting_write_schedule_or_restore_interception(self):
        for number in ("9903", "9901", "9902", "9905"):
            source = ET.tostring(self.control(number), encoding="unicode").lower()
            for forbidden in ("skin.set", "skin.reset", "setsetting", "alarmclock(",
                              "advanced_editor", "advanced_copy_config", "sets=", "archive=",
                              "reloadskin", "activatewindow", "notification("):
                self.assertNotIn(forbidden, source)
        for n in self.settings.findall(".//onclick"):
            if "script.xbmcbackup" in (n.text or ""):
                self.assertIn(n.text, {
                    "Addon.OpenSettings(script.xbmcbackup)", "InstallAddon(script.xbmcbackup)",
                    "RunScript(script.xbmcbackup,mode=backup)",
                    "RunScript(script.xbmcbackup,mode=restore)",
                })

    def test_english_ids_unique_and_changed_strings_have_matching_fallback(self):
        ids = re.findall(r'msgctxt "#(\d+)"', self.po)
        self.assertEqual(len(ids), len(set(ids)))
        for number in ("31028", "31031", "31034", "31064", "31066", "31910", "31508"):
            self.assertRegex(self.po, r'msgctxt "#' + number + r'"\nmsgid "([^"\n]+)"\nmsgstr "\1"')

    def test_docs_preserve_exact_paths_restore_risk_and_separate_checkpoints(self):
        doc = (ROOT / "docs/BACKUP-RESTORE.md").read_text()
        for token in ("Stage 12A", "1.7.3", "Kodi Omega 21.3", "Stage 12B",
                      "special://home/userdata/addon_data/skin.aura/",
                      "special://home/userdata/addon_data/script.skinshortcuts/",
                      "special://profile/addon_data/script.xbmcbackup/custom_paths.json",
                      "always_prompt_restore_settings=false", "system_settings",
                      "Canceling", "multiselect", "Kodi Lab checkpoint is separate",
                      "native manual backup has passed", "No Kodi operations are authorized",
                      "run-source-check.sh", "version-specific Omega Toolkit checks separately"):
            self.assertIn(token, doc)
        for number in range(9901, 9906):
            self.assertIn("`%s`" % number, doc)


if __name__ == "__main__":
    unittest.main()
