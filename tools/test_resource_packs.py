"""Stage 11A source contracts only, not a Kodi selector or native focus test.

Stdlib XML/text inspection only. No runtime imports, network or subprocesses.
"""

from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
ROWS = (
    ("9051", "weather.icons", "weathericons", "Weather", "31501", "31504"),
    ("9052", "aura.resource.moviegenres", "moviegenreicons", "Genre", "31502", "31505"),
    ("9053", "aura.resource.studios", "studios", "Studio", "31503", "31506"),
)


class ResourcePackContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.settings = ET.parse(ROOT / "1080i/SkinSettings.xml").getroot()
        cls.labels = ET.parse(ROOT / "1080i/Includes_Labels.xml").getroot()

    def control(self, number):
        return self.settings.find(".//control[@id='%s']" % number)

    def test_exact_native_one_argument_property_and_type_not_category_or_skinstring(self):
        for number, prefix, category, *_ in ROWS:
            with self.subTest(row=number):
                actions = self.control(number).findall("onclick")
                expected = ("RunScript(script.image.resource.select,property=" + prefix
                            + "&type=resource.images." + category + ")")
                self.assertEqual([n.text for n in actions], [expected])
                self.assertEqual(actions[0].attrib, {})
                self.assertEqual(expected.count(","), 1)
                self.assertEqual(dict(p.split("=") for p in expected[:-1].split(",")[1].split("&")),
                                 {"property": prefix, "type": "resource.images." + category})

    def test_category_and_closed_row_navigation_preserve_native_modal_context(self):
        ids = [n.get("id") for n in self.settings.findall(".//control[@id]")]
        self.assertEqual(len(ids), len(set(ids)))
        category = self.control("9010")
        self.assertEqual(category.get("type"), "togglebutton")
        self.assertIn(category, list(self.control("9000")))
        self.assertEqual(category.findtext("label"), "$LOCALIZE[31500]")
        self.assertEqual(category.findtext("onfocus"), "SetProperty(CurrentFocus,$NUMBER[9010])")
        self.assertEqual(category.findtext("onright"), "9051")
        self.assertEqual(category.findtext("include"), "Defs_Settings_Button")
        self.assertIn("CurrentFocus),9010)", category.findtext("usealttexture"))
        self.assertIsNone(category.find("onclick"))
        for index, (number, *_) in enumerate(ROWS):
            control = self.control(number)
            self.assertIn(control, list(self.control("9999")))
            self.assertEqual(control.get("type"), "button")
            self.assertEqual(control.findtext("visible"), "Integer.IsEqual(Window.Property(CurrentFocus),9010)")
            self.assertEqual(control.findtext("include"), "Defs_Settings_Button")
            self.assertEqual(control.findtext("enable"), "System.AddonIsEnabled(script.image.resource.select)")
            self.assertEqual(control.findtext("onleft"), "9010")
            self.assertEqual(control.findtext("onup"), ROWS[(index - 1) % 3][0])
            self.assertEqual(control.findtext("ondown"), ROWS[(index + 1) % 3][0])
            # No focus actions, reload, window replacement or reset after RunScript.
            self.assertIsNone(control.find("onfocus"))
            self.assertEqual(len(control.findall("onclick")), 1)
        self.assertEqual(self.control("9000").findtext("onright"), "9999")
        self.assertEqual(self.control("9999").findtext("onleft"), "9000")

    def test_absent_path_true_default_then_saved_name_then_nameless_legacy_path(self):
        for number, prefix, _, name, label, default in ROWS:
            variable = "Aura_Resource_" + name + "Name"
            self.assertEqual(self.control(number).findtext("label"), "$LOCALIZE[" + label + "]")
            self.assertEqual(self.control(number).findtext("label2"), "$VAR[" + variable + "]")
            values = self.labels.find("variable[@name='%s']" % variable).findall("value")
            self.assertEqual([(n.get("condition"), n.text) for n in values], [
                ("String.IsEmpty(Skin.String(" + prefix + ".path))", "$LOCALIZE[" + default + "]"),
                ("!String.IsEmpty(Skin.String(" + prefix + ".name))", "$INFO[Skin.String(" + prefix + ".name)]"),
                (None, "$INFO[Skin.String(" + prefix + ".path)]"),
            ])

    def test_skin_default_cancel_get_more_help_and_localized_english_fallback(self):
        po = (ROOT / "language/resource.language.en_gb/strings.po").read_text()
        ids = re.findall(r'msgctxt "#(\d+)"', po)
        self.assertEqual(len(ids), len(set(ids)))
        entries = dict(re.findall(r'msgctxt "#(\d+)"\nmsgid "([^"\n]+)"\nmsgstr "[^"\n]+"', po))
        for number in range(31500, 31508):
            self.assertIn(str(number), entries)
            self.assertNotIn(";", entries[str(number)])
        self.assertEqual(entries["31504"], "Default: weather provider icons")
        self.assertEqual(entries["31505"], "Default: Movie Genre Icons - Transparent")
        self.assertEqual(entries["31506"], "Default: Studio Icons - White")
        for phrase in ("Choose Skin default in the selector", "restore the default", "Cancel keeps", "official repository",
                       "separate install action", "saved only", "artwork is unchanged"):
            self.assertIn(phrase, entries["31507"])
        self.assertNotIn("None", entries["31507"])
        self.assertRegex(po, r'msgctxt "#31507"\nmsgid "([^"\n]+)"\nmsgstr "\1"')
        help_control = self.settings.find(".//control[@description='Resource selection help']")
        self.assertEqual(help_control.findtext("label"), "$LOCALIZE[31507]")
        self.assertEqual(help_control.findtext("visible"), "Integer.IsEqual(Window.Property(CurrentFocus),9010)")
        self.assertLessEqual(3 * 80 + int(help_control.findtext("height")), 720)

    def test_existing_weather_routes_and_actual_defaults_not_white_weather_assumption(self):
        action = "RunScript(script.image.resource.select,property=weather.icons&type=resource.images.weathericons)"
        weather = ET.parse(ROOT / "1080i/MyWeather.xml").getroot()
        self.assertEqual(weather.find(".//control[@id='9006']/onclick").text, action)
        items = ET.parse(ROOT / "1080i/Includes_Items.xml").getroot()
        self.assertEqual(len([n for n in items.iter("onclick") if n.text == action]), 1)
        self.assertEqual(items.find("include[@name='Items_Settings']/content/item[@id='4']/onclick").text,
                         "ReplaceWindow(SkinSettings)")
        weather_source = (ROOT / "1080i/Includes_Weather.xml").read_text()
        self.assertIn("$INFO[Window(weather).Property(Current.ConditionIcon)]", weather_source)
        self.assertIn("String.IsEmpty(Skin.String(weather.icons.path))", weather_source)
        self.assertIn("String.Contains(Skin.String(weather.icons.path),animated)", weather_source)
        self.assertIn("$INFO[Window(weather).Property($PARAM[day].FanartCode),,.png]", weather_source)
        images = ET.parse(ROOT / "1080i/Includes_Images.xml").getroot()
        self.assertEqual(images.findtext("variable[@name='Image_GenreIcons_Path']/value"),
                         "resource://resource.images.moviegenreicons.transparent/")

    def test_new_prefixes_only_in_settings_and_label_variables_not_renderers_or_startup(self):
        for path in (ROOT / "1080i").glob("*.xml"):
            text = path.read_text()
            if "aura.resource." in text:
                self.assertIn(path.name, {"SkinSettings.xml", "Includes_Labels.xml"})
        for node in self.settings:
            if node.tag in {"onload", "onunload"}:
                self.assertNotIn("resource", node.text.lower())
        for number, *_ in ROWS:
            xml = ET.tostring(self.control(number), encoding="unicode").lower()
            for forbidden in ("installaddon(", "runplugin(", "skin.set", "skin.reset",
                              "activatewindow(", "alarmclock(", "reloadskin(", ".py"):
                self.assertNotIn(forbidden, xml)

    def test_mandatory_dependencies_and_extension_points_unchanged(self):
        addon = ET.parse(ROOT / "addon.xml").getroot()
        self.assertEqual([(n.get("addon"), n.get("version"), n.get("optional"))
                          for n in addon.findall("requires/import")], [
            ("xbmc.gui", "5.17.0", None), ("script.skinshortcuts", "2.0.3", None),
            ("script.globalsearch", "9.0.5", None), ("script.image.resource.select", "0.0.5", None),
            ("resource.images.weathericons.white", "0.0.6", None),
            ("resource.images.moviegenreicons.transparent", "0.0.6", None),
            ("script.embuary.info", "2.0.8", None), ("script.embuary.helper", "2.0.8", None),
            ("plugin.video.themoviedb.helper", "5.4.16", None),
            ("resource.images.studios.white", "0.0.25", None),
            ("script.skin.info.service", "2.0.0", None), ("script.xbmcbackup", "1.7.3", None),
        ])
        self.assertEqual([n.get("point") for n in addon.findall("extension")],
                         ["xbmc.gui.skin", "xbmc.addon.metadata"])

    def test_documented_native_four_field_reset_and_qualification_boundaries(self):
        doc = (ROOT / "docs/RESOURCE-PACKS.md").read_text()
        self.assertNotIn(";", doc.replace("&amp;", ""))
        for number, prefix, category, *_ in ROWS:
            for token in (number, prefix, "resource.images." + category):
                self.assertIn(token, doc)
        for token in ("`.name`, `.path`, `.ext` and `.multi`", "3.0.2", "0.0.34",
                      "permission-blocked", "does not change any", "Stage 11B",
                      "pending", "Skin default", "15109", "Kodi 21.3", "entry 0",
                      "Cancel", "Get more", "startswith(type)"):
            self.assertIn(token, doc)


if __name__ == "__main__":
    unittest.main()
