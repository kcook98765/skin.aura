"""Resource-pack source/output contracts, not a Kodi renderer or focus test.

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
        cls.images = ET.parse(ROOT / "1080i/Includes_Images.xml").getroot()
        cls.weather = ET.parse(ROOT / "1080i/Includes_Weather.xml").getroot()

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
        for phrase in ("Skin default restores the default", "Cancel keeps", "official repository",
                       "optional installation", "native movie-genre rows only", "flat PNG or JPG"):
            self.assertIn(phrase, entries["31507"])
        self.assertNotIn("None", entries["31507"])
        for phrase in ("stage", "gate", "saved only", "unchanged"):
            self.assertNotIn(phrase, entries["31507"])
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
        self.assertIn("$INFO[Window(weather).Property($PARAM[day].FanartCode)]$VAR[Aura_WeatherExt]", weather_source)
        images = ET.parse(ROOT / "1080i/Includes_Images.xml").getroot()
        self.assertEqual(images.findtext("variable[@name='Image_GenreIcons_Path']/value"),
                         "resource://resource.images.moviegenreicons.transparent/")

    def test_new_prefixes_only_in_authorized_consumers_not_startup(self):
        for path in (ROOT / "1080i").glob("*.xml"):
            text = path.read_text()
            if "aura.resource." in text:
                self.assertIn(path.name, {"SkinSettings.xml", "Includes_Labels.xml",
                                          "Includes_Images.xml", "Includes_Object.xml"})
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
        dependencies = [(n.get("addon"), n.get("version"), n.get("optional"))
                        for n in addon.findall("requires/import")]
        # Stage 14 adds a direct core Python requirement; all other declarations
        # retain their exact existing baseline, including order and duplicates.
        self.assertEqual([d for d in dependencies if d[0] == "xbmc.python"],
                         [("xbmc.python", "3.0.1", None)])
        self.assertEqual([d for d in dependencies if d[0] != "xbmc.python"], [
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
        for number, prefix, category, *_ in ROWS:
            for token in (number, prefix, "resource.images." + category):
                self.assertIn(token, doc)
        for token in ("`.name`, `.path`, `.ext` and `.multi`", "3.0.2", "0.0.34", "2.0.2", "2.0.8",
                      "Skin default", "15109", "Kodi Omega 21.3", "entry 0",
                      "Cancel", "Get more", "startswith(type)", "7433", "CC BY-SA 3.0 US",
                      "blank", "recursive", "Multiimage", "PNG/JPG", "161×109"):
            self.assertIn(token, doc)

    def test_all_runtime_xml_parses_and_new_symbols_are_unique(self):
        for path in ROOT.rglob("*.xml"):
            with self.subTest(path=path.relative_to(ROOT)):
                ET.parse(path)
        names = []
        for path in (ROOT / "1080i").glob("*.xml"):
            xml = ET.parse(path).getroot()
            names += [n.get("name") for n in xml if n.tag in {"variable", "expression"}
                      and n.get("name", "").startswith(("Aura_", "Aura."))]
        self.assertEqual(len(names), len(set(names)))

    def test_footer_reservation_without_new_settings_controls_or_navigation_changes(self):
        left = self.control("9000")
        self.assertEqual(left.findtext("bottom"), "80")
        self.assertEqual([n.get("id") for n in left.findall("control")],
                         [str(n) for n in range(9001, 9011)])
        self.assertEqual(left.findtext("include"), "Defs_Settings_OnLeft")
        self.assertEqual(self.settings.findtext("defaultcontrol"), "300")

    def test_static_path_format_and_native_scope_output_contracts(self):
        # This small evaluator tests only our string/boolean source expressions.
        # It does not emulate Kodi allocation, texture loading or UI behavior.
        for prefix, path_var in (("weather.icons", "Aura_WeatherPath"),
                                 ("aura.resource.moviegenres", "Aura_GenrePath"),
                                 ("aura.resource.studios", "Aura_StudioPath")):
            for path in ("resource://pack.id/", "resource://pack.id", "/local/icons/", "/local/icons"):
                data = {"Skin.String(" + prefix + ".path)": path}
                self.assertEqual(self.render("$VAR[" + path_var + "]", data), path.rstrip("/") + "/")
        genre = {"ListItem.FolderPath": "videodb://movies/genres/1/", "ListItem.Label": "Action", "ListItem.IsFolder": True,
                 "System.HasAddon(resource.images.moviegenreicons.transparent)": True}
        self.assertEqual(self.render("$VAR[Aura_GenreIcon]", genre),
                         "resource://resource.images.moviegenreicons.transparent/Action.png")
        selected = dict(genre, **{"Skin.String(aura.resource.moviegenres.path)": "resource://genres.coloured/",
                                 "Skin.String(aura.resource.moviegenres.ext)": ".jpg"})
        self.assertEqual(self.render("$VAR[Aura_GenreIcon]", selected), "resource://genres.coloured/Action.jpg")
        self.assertEqual(self.render("$VAR[Aura_GenreFallback]", selected),
                         "resource://resource.images.moviegenreicons.transparent/Action.png")
        for itempath in ("videodb://tvshows/genres/1/", "musicdb://genres/1/",
                         "plugin://arbitrary/Genres", "videodb://movies/titles/1/"):
            sample = dict(selected, **{"ListItem.FolderPath": itempath})
            self.assertEqual(self.render("$VAR[Aura_GenreIcon]", sample),
                             "resource://resource.images.moviegenreicons.transparent/Action.png")
        for extra in ({"Skin.String(aura.resource.moviegenres.ext)": ".gif"},
                      {"Skin.String(aura.resource.moviegenres.ext)": ""},
                      {"Skin.HasSetting(aura.resource.moviegenres.multi)": True},
                      {"ListItem.IsParentFolder": True}, {"ListItem.IsFolder": False},
                      {"ListItem.DBType": "movie"}, {"ListItem.DBType": "actor"}):
            self.assertFalse(self.condition("$EXP[Aura.GenreSelected]", dict(selected, **extra)))

    def test_weather_legacy_ext_multi_and_provider_fallbacks(self):
        self.assertEqual(self.render("$VAR[Aura_WeatherExt]", {}), ".png")
        self.assertEqual(self.render("$VAR[Aura_WeatherExt]", {"Skin.String(weather.icons.ext)": ".jpg"}), ".jpg")
        old = {"Skin.String(weather.icons.path)": "/legacy/animated/"}
        self.assertTrue(self.condition("$EXP[Aura.WeatherMulti]", old))
        self.assertFalse(self.condition("$EXP[Aura.WeatherMulti]", dict(old, **{"Skin.String(weather.icons.ext)": ".png"})))
        self.assertTrue(self.condition("$EXP[Aura.WeatherMulti]", {"Skin.HasSetting(weather.icons.multi)": True}))
        textures = self.weather.findall(".//texture[@fallback]")
        self.assertEqual([n.get("fallback") for n in textures], [
            "$INFO[Window(weather).Property(Current.ConditionIcon)]",
            "$INFO[Window(weather).Property($PARAM[day].OutlookIcon)]"])
        for texture, code, icon in ((textures[0], "Current.FanartCode", "Current.ConditionIcon"),
                                    (textures[1], "Day3.FanartCode", "Day3.OutlookIcon")):
            data = {"Skin.String(weather.icons.path)": "resource://weather.coloured/",
                    "Window(weather).Property(" + code + ")": "32",
                    "Window(weather).Property(" + icon + ")": "provider/original.png"}
            self.assertEqual(self.render(texture.text.replace("$PARAM[day]", "Day3"), data),
                             "resource://weather.coloured/32.png")
            self.assertEqual(self.render(texture.get("fallback").replace("$PARAM[day]", "Day3"), data),
                             "provider/original.png")
        for control in self.weather.findall(".//control"):
            if control.find("texture") is not None or control.find("imagepath") is not None:
                self.assertEqual(control.findtext("width"), "256")
                self.assertEqual(control.findtext("height"), "256")
                self.assertEqual(control.findtext("centerleft"), "50%")
                self.assertEqual(control.find("aspectratio").attrib, {"align": "center", "aligny": "center"})
        for multi in self.weather.findall(".//control[@type='multiimage']"):
            self.assertEqual(multi.findtext("timeperimage"), "50")
            self.assertEqual(multi.findtext("fadetime"), "10")
            self.assertIsNone(multi.find("imagepath").get("fallback"))

    def test_entire_studio_name_default_generic_and_info_contracts(self):
        sample = {"ListItem.FolderPath": "videodb://movies/studios/1/", "ListItem.Label": "20th Century Fox", "ListItem.IsFolder": True,
                  "ListItem.Studio": "A / B", "Skin.String(aura.resource.studios.path)": "resource://studio.pack/",
                  "Skin.String(aura.resource.studios.ext)": ".png"}
        self.assertEqual(self.render("$VAR[Aura_StudioIcon]", sample), "resource://studio.pack/20th Century Fox.png")
        self.assertEqual(self.render("$VAR[Aura_StudioFallback]", sample),
                         "resource://resource.images.studios.white/20th Century Fox.png")
        self.assertEqual(self.render("$VAR[Aura_StudioInfoIcon]", sample), "resource://studio.pack/A / B.png")
        self.assertEqual(self.render("$VAR[Aura_StudioFallback]", {}), "DefaultStudios.png")
        self.assertEqual(self.render("$VAR[Aura_GenreFallback]", {}), "DefaultGenre.png")
        self.assertEqual(self.render("$VAR[Aura_GenreWidgetFallback]", {}), "DefaultGenres.png")
        dialog = ET.parse(ROOT / "1080i/DialogVideoInfo.xml").getroot()
        studio = next(c for c in dialog.findall(".//control") if c.findtext("texture") == "$VAR[Aura_StudioInfoIcon]")
        self.assertEqual((studio.findtext("width"), studio.findtext("height"), studio.findtext("right")), ("161", "109", "0"))
        self.assertEqual(studio.find("texture").get("fallback"), "$INFO[ListItem.Studio,resource://resource.images.studios.white/,.png]")
        poster = ET.tostring(self.images.find("variable[@name='Image_Poster']"), encoding="unicode")
        self.assertIn("$VAR[Image_GenreIcons]", poster)
        self.assertNotIn("Aura_Genre", poster)
        for expression in self.images.findall("expression"):
            if expression.get("name", "").startswith(("Aura.Genre", "Aura.Studio", "Aura.MovieGenre")):
                self.assertNotIn("SkinInfo", expression.text)
                self.assertNotIn("PluginName", expression.text)

    def test_every_consumer_and_explicit_object_context_geometry(self):
        expected = {"Includes_Widgets.xml": {"$VAR[Aura_GenreIcon]": 1, "$VAR[Aura_StudioIcon]": 1},
                    "Includes_View_Posters.xml": {"$VAR[Aura_GenreIcon]": 2, "$VAR[Aura_StudioIcon]": 2}}
        for filename, counts in expected.items():
            xml = ET.parse(ROOT / "1080i" / filename).getroot()
            for label, count in counts.items():
                textures = [n for n in xml.iter("texture") if n.text == label]
                self.assertEqual(len(textures), count)
                self.assertTrue(all(n.get("fallback", "").startswith("$VAR[Aura_") for n in textures))
        obj = ET.parse(ROOT / "1080i/Includes_Object.xml").getroot()
        for family in ("Genre", "Studio"):
            optional = next(c for c in obj.findall(".//control")
                            if (c.findtext("texture") or "").startswith("$VAR[Aura_" + family + "Path]"))
            texture = optional.find("texture")
            self.assertIn("$PARAM[container]ListItem.Label", texture.text)
            self.assertIn("$PARAM[container]ListItem.Label", texture.get("fallback"))
            self.assertIsNone(optional.find("bordersize"))
            self.assertNotIn("colordiffuse", texture.attrib)
            self.assertEqual(optional.findtext("aspectratio"), "$PARAM[aspect]")
            self.assertEqual(texture.get("diffuse"), "diffuse/bigposter.png")
            self.assertIn("$EXP[Aura." + family + "Selected]", optional.findtext("visible"))
        # No new runtime calls/probes anywhere in the resource definitions.
        for xml in (self.images, self.weather):
            source = ET.tostring(xml, encoding="unicode")
            for forbidden in ("RunScript(", "RunPlugin(", "Library.HasContent", "System.FileExists", "Files.GetDirectory"):
                self.assertNotIn(forbidden, source)

    def test_local_row_resources_disable_lazy_crossfade_without_changing_other_consumers(self):
        # Kodi 21.3 implicitly crossfades lazy textures with a fallback. If both
        # new files fail, it can retain the previous row's image indefinitely.
        # This is a source contract, not an emulation of CGUIImage::Process.
        for filename, count in (("Includes_Object.xml", 2),
                                ("Includes_View_Posters.xml", 4),
                                ("Includes_Widgets.xml", 2)):
            xml = ET.parse(ROOT / "1080i" / filename).getroot()
            controls = [c for c in xml.iter("control")
                        if (c.findtext("texture") or "").startswith((
                            "$VAR[Aura_GenrePath]", "$VAR[Aura_StudioPath]",
                            "$VAR[Aura_GenreIcon]", "$VAR[Aura_StudioIcon]"))]
            self.assertEqual(len(controls), count, filename)
            for control in controls:
                with self.subTest(file=filename, texture=control.findtext("texture")):
                    self.assertEqual(control.get("type"), "image")
                    self.assertEqual(control.find("texture").get("background"), "false")
                    self.assertTrue(control.find("texture").get("fallback"))
                    self.assertIsNone(control.find("fadetime"))
        obj = ET.parse(ROOT / "1080i/Includes_Object.xml").find("include[@name='Object_BigPoster']")
        for texture in obj.iter("texture"):
            if not texture.text.startswith(("$VAR[Aura_GenrePath]", "$VAR[Aura_StudioPath]")):
                self.assertEqual(texture.get("background"), "true")
        dialog = ET.parse(ROOT / "1080i/DialogVideoInfo.xml").getroot()
        info = next(n for n in dialog.iter("texture") if n.text == "$VAR[Aura_StudioInfoIcon]")
        self.assertEqual(info.attrib, {
            "colordiffuse": "main_fg_100",
            "fallback": "$INFO[ListItem.Studio,resource://resource.images.studios.white/,.png]"})

    def bigposter_images(self, data):
        """Evaluate source visibility through every ancestor, not Kodi rendering."""
        definition = ET.parse(ROOT / "1080i/Includes_Object.xml").find(
            "include[@name='Object_BigPoster']/definition")
        result = []

        def visit(node):
            for visible in node.findall("visible"):
                text = visible.text.replace("$PARAM[container]", "").replace(
                    "$PARAM[visible]", "!Container.IsUpdating")
                if not self.condition(text, data):
                    return
            if node.find("texture") is not None:
                result.append(node)
            for child in node.findall("control"):
                visit(child)

        visit(definition)
        return result

    def test_list_bigposter_selected_texture_is_live_and_exclusive(self):
        for family, category, prefix, label, extension, default in (
                ("Genre", "genres", "moviegenres", "Action", ".jpg",
                 "resource://resource.images.moviegenreicons.transparent/Action.png"),
                ("Studio", "studios", "studios", "20th Century Fox", ".png",
                 "resource://resource.images.studios.white/20th Century Fox.png")):
            with self.subTest(family=family):
                sample = {"ListItem.FolderPath": "videodb://movies/" + category + "/2/",
                          "Container.FolderPath": "videodb://movies/" + category + "/",
                          "Container.Content(" + category + ")": True,
                          "ListItem.Label": label, "ListItem.DBType": family.lower(),
                          "ListItem.IsFolder": True,
                          "System.HasAddon(resource.images.moviegenreicons.transparent)": True,
                          "Skin.String(aura.resource." + prefix + ".path)": "resource://selected.pack/",
                          "Skin.String(aura.resource." + prefix + ".ext)": extension}
                active = self.bigposter_images(sample)
                self.assertEqual(len(active), 1)
                texture = active[0].find("texture")
                text = texture.text.replace("$PARAM[container]", "")
                fallback = texture.get("fallback").replace("$PARAM[container]", "")
                self.assertEqual(self.render(text, sample), "resource://selected.pack/" + label + extension)
                self.assertEqual(self.render(fallback, sample), default)
                self.assertIsNone(active[0].find("bordersize"))
                self.assertNotIn("colordiffuse", texture.attrib)
                self.assertEqual(active[0].findtext("aspectratio"), "$PARAM[aspect]")
                self.assertEqual(active[0].find("aspectratio").attrib,
                                 {"aligny": "center", "scalediffuse": "false"})
                self.assertEqual(texture.get("diffuse"), "diffuse/bigposter.png")
                generic = self.bigposter_images(dict(sample, **{
                    "Skin.String(aura.resource." + prefix + ".path)": ""}))[0]
                self.assertEqual(
                    [(c.tag, c.text, c.attrib) for c in active[0]
                     if c.tag not in ("texture", "visible")],
                    [(c.tag, c.text, c.attrib) for c in generic
                     if c.tag not in ("texture", "visible")])
                self.assertEqual(
                    {k: v for k, v in texture.attrib.items() if k not in ("fallback", "background")},
                    {k: v for k, v in generic.find("texture").attrib.items()
                     if k not in ("fallback", "background")})
                # Default/unsupported selection and non-library rows retain the
                # existing general image, not a newly layered default icon.
                for extra in (
                        {"Skin.String(aura.resource." + prefix + ".path)": ""},
                        {"Skin.String(aura.resource." + prefix + ".ext)": ".gif"},
                        {"Skin.HasSetting(aura.resource." + prefix + ".multi)": True},
                        {"ListItem.DBType": "movie"}, {"ListItem.DBType": "actor"},
                        {"ListItem.IsFolder": False},
                        {"ListItem.FolderPath": "plugin://other/Genres/2/",
                         "Container.FolderPath": "plugin://other/Genres/"}):
                    unchanged = self.bigposter_images(dict(sample, **extra))
                    self.assertEqual([c.findtext("texture") for c in unchanged], ["$PARAM[variable]"])
                    self.assertEqual(unchanged[0].find("texture").get("fallback"), "DefaultAddonImages.png")
                for art in ("poster", "tvshow.poster", "season.poster"):
                    explicit = self.bigposter_images(dict(sample, **{"ListItem.Art(" + art + ")": "local.jpg"}))
                    self.assertEqual([c.findtext("texture") for c in explicit], ["$PARAM[variable]"])
                    self.assertEqual(explicit[0].findtext("aspectratio"), "scale")
                parent = self.bigposter_images(dict(sample, **{"ListItem.IsParentFolder": True}))
                self.assertFalse(any("Aura_" in c.findtext("texture") for c in parent))
                if family == "Genre":
                    for root in ("videodb://tvshows/genres/", "musicdb://genres/"):
                        excluded = self.bigposter_images(dict(sample, **{
                            "ListItem.FolderPath": root + "2/", "Container.FolderPath": root}))
                        self.assertEqual([c.findtext("texture") for c in excluded], ["$PARAM[variable]"])

    def test_dormant_parent_branch_has_no_stage11_selection_logic(self):
        obj = ET.parse(ROOT / "1080i/Includes_Object.xml").find("include[@name='Object_BigPoster']")
        parent = next(c for c in obj.findall(".//control[@type='group']")
                      if c.findtext("visible") == "$PARAM[container]ListItem.IsParentFolder")
        source = ET.tostring(parent, encoding="unicode")
        self.assertNotIn("Aura.", source)
        self.assertNotIn("Aura_", source)
        self.assertNotIn("aura.resource.", source)
        self.assertEqual(len(parent.findall("control[@type='image']")), 4)

    def symbol(self, tag, name):
        return next((n for tree in (self.images, self.weather) for n in tree.findall(tag)
                     if n.get("name") == name), None)

    def condition(self, text, data):
        text = re.sub(r"\$EXP\[([^]]+)\]", lambda m: "[" + self.symbol("expression", m[1]).text + "]", text)
        if "$EXP[" in text:
            return self.condition(text, data)
        # Split boolean operators only outside parentheses and bracket groups.
        for operator, combine in (("|", any), ("+", all)):
            depth = 0
            start = 0
            pieces = []
            for index, char in enumerate(text):
                if char in "([":
                    depth += 1
                elif char in ")]":
                    depth -= 1
                elif char == operator and depth == 0:
                    pieces.append(text[start:index].strip())
                    start = index + 1
            if pieces:
                return combine(self.condition(p, data) for p in pieces + [text[start:].strip()])
        text = text.strip()
        if text.startswith("!"):
            return not self.condition(text[1:], data)
        if text.startswith("[") and text.endswith("]"):
            return self.condition(text[1:-1], data)
        match = re.fullmatch(r"String\.(IsEmpty|IsEqual|StartsWith|EndsWith|Contains)\((.*)\)", text)
        if match:
            op, args = match.groups()
            key, _, value = args.partition(",")
            actual = str(data.get(key, ""))
            return {"IsEmpty": lambda: not actual, "IsEqual": lambda: actual.lower() == value.lower(),
                    "StartsWith": lambda: actual.lower().startswith(value.lower()),
                    "EndsWith": lambda: actual.lower().endswith(value.lower()),
                    "Contains": lambda: value.lower() in actual.lower()}[op]()
        return bool(data.get(text, False))

    def render(self, text, data):
        def variable(match):
            node = self.symbol("variable", match[1])
            self.assertIsNotNone(node, match[1])
            for value in node.findall("value"):
                if value.get("condition") is None or self.condition(value.get("condition"), data):
                    return self.render(value.text or "", data)
            return ""
        text = re.sub(r"\$VAR\[([^]]+)\]", variable, text)
        def info(match):
            parts = match[1].split(",")
            value = str(data.get(parts[0], ""))
            return ((parts[1] if len(parts) > 1 else "") + value
                    + (parts[2] if len(parts) > 2 else "")) if value else ""
        return re.sub(r"\$INFO\[([^]]+)\]", info, text)


if __name__ == "__main__":
    unittest.main()
