"""Stage 10A/10B contracts, not a Kodi UI, SQL engine or native fixture test.

Run: python3 -B -m unittest discover -s tools -p 'test_library_overview.py' -v
Only stdlib and the pure adapter are executed. No Kodi/provider imports, network,
deployment, subprocess, pin override, source mutation or production authority.
"""

import ast
import importlib.util
import json
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "resources/library_overview.py"
WINDOW = ROOT / "1080i/Custom_1142_LibraryOverview.xml"
MAINTENANCE = ROOT / "1080i/Custom_1143_LibraryMaintenance.xml"
SPEC = importlib.util.spec_from_file_location("aura_library_overview", ADAPTER)
overview = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(overview)
P = overview.PREFIX


def reply(total):
    return json.dumps({"jsonrpc": "2.0", "id": 1,
                       "result": {"limits": {"start": 0, "end": min(total, 1), "total": total}}})


class WindowProperties:
    """Property sink only: does not pretend to implement Kodi window behavior."""

    def __init__(self):
        self.values = {}
        self.writes = []

    def setProperty(self, key, value):
        self.values[key] = value
        self.writes.append((key, value))

    def getProperty(self, key):
        return self.values.get(key, "")

    def clearProperty(self, key):
        self.values.pop(key, None)


class CountContracts(unittest.TestCase):
    def test_exact_method_and_bounded_no_sort_or_details(self):
        methods = ("VideoLibrary.GetMovies", "VideoLibrary.GetTVShows",
                   "VideoLibrary.GetEpisodes", "VideoLibrary.GetMusicVideos",
                   "AudioLibrary.GetArtists", "AudioLibrary.GetAlbums", "AudioLibrary.GetSongs")
        self.assertEqual(tuple(overview.METHODS.values()), methods)
        for entity in overview.VIDEO + overview.AUDIO:
            query = overview.request(entity, "Total")
            self.assertEqual(query["method"], overview.METHODS[entity])
            self.assertEqual(query["params"]["limits"], {"start": 0, "end": 1})
            self.assertEqual((query["jsonrpc"], query["id"]), ("2.0", 1))
            self.assertNotIn("properties", query["params"])
            self.assertNotIn("sort", query["params"])
        self.assertEqual(overview.request("Artists", "Total")["params"],
                         {"limits": {"start": 0, "end": 1},
                          "albumartistsonly": True, "allroles": False})
        self.assertEqual(overview.request("Albums", "Total")["params"],
                         {"limits": {"start": 0, "end": 1}, "includesingles": False})
        self.assertEqual(overview.request("Songs", "Total")["params"],
                         {"limits": {"start": 0, "end": 1},
                          "includesingles": True, "singlesonly": False})

    def test_exact_watch_and_resume_filters(self):
        expected = {
            "Watched": {"field": "playcount", "operator": "greaterthan", "value": "0"},
            "Unwatched": {"field": "playcount", "operator": "is", "value": "0"},
            "InProgress": {"field": "inprogress", "operator": "true", "value": ""},
        }
        nonempty = {"field": "numepisodes", "operator": "greaterthan", "value": "0"}
        self.assertEqual(overview.request("Series", "Total")["params"]["filter"], nonempty)
        for entity in overview.VIDEO:
            for metric, rule in expected.items():
                if entity == "MusicVideos" and metric == "InProgress":
                    with self.assertRaises(ValueError):
                        overview.request(entity, metric)
                    continue
                actual = overview.request(entity, metric)["params"]["filter"]
                self.assertEqual(actual, {"and": [nonempty, rule]} if entity == "Series" else rule)
        for entity in overview.AUDIO:
            for metric in expected:
                with self.assertRaises(ValueError):
                    overview.request(entity, metric)

    def test_emitted_rules_require_value_including_boolean_negative_schema_control(self):
        # Exact required-key contract of Kodi 21.3 List.Filter.Rule. This is not
        # a replacement for the entire native JSON-RPC schema validator.
        def check_rules(node):
            if "and" in node:
                for child in node["and"]:
                    check_rules(child)
            else:
                self.assertEqual(set(node), {"field", "operator", "value"})
                self.assertIsInstance(node["field"], str)
                self.assertIsInstance(node["operator"], str)
                self.assertIsInstance(node["value"], str)

        queries = []
        def execute(query):
            queries.append(json.loads(query))
            return reply(0)
        overview.collect(execute, lambda: True, lambda _: None)
        self.assertEqual(len(queries), 18)
        for query in queries:
            if "filter" in query["params"]:
                check_rules(query["params"]["filter"])
        for entity in ("Movies", "Series", "Episodes"):
            condition = overview.request(entity, "InProgress")["params"]["filter"]
            if entity == "Series":
                condition = condition["and"][-1]
            self.assertEqual(condition, {"field": "inprogress", "operator": "true", "value": ""})
            # The previously emitted rule must fail this same contract.
            broken = dict(condition)
            del broken["value"]
            with self.assertRaises(AssertionError):
                check_rules(broken)

    def test_zero_and_whole_total_never_length_or_one_row_limit(self):
        self.assertEqual(overview.read_total(reply(0)), 0)
        self.assertEqual(overview.read_total(reply(128432)), 128432)
        self.assertEqual(overview.read_total(reply(1)), 1)

    def test_unavailable_is_never_coerced_to_zero(self):
        invalid = [None, "", "not json", "null", "[]", "{}",
                   '{"id":1,"error":{"code":-32602}}',
                   '{"id":2,"result":{"limits":{"total":0}}}',
                   '{"id":1,"result":{"movies":[]}}']
        for total in (None, True, False, -1, "0", 1.0, {}, []):
            invalid.append(json.dumps({"id": 1, "result": {"limits": {"total": total}}}))
        for value in invalid:
            with self.subTest(value=value):
                self.assertIsNone(overview.read_total(value))

    def test_percentage_same_entity_and_empty_hidden(self):
        for total, watched, unwatched, expected in ((0, 0, 0, ""), (4, 0, 4, "0.0%"),
                                                    (3, 1, 2, "33.3%"), (4, 4, 0, "100.0%")):
            values = overview.reconcile(dict(Total=total, Watched=watched, Unwatched=unwatched))
            self.assertEqual(values["Percent"], expected)
        self.assertEqual(overview.reconcile(dict(Total=None, Watched=1))["Percent"], "")
        self.assertEqual(overview.reconcile(dict(Total=4, Watched=None))["Percent"], "")

    def test_resume_overlap_never_subtracted_from_watch_partition(self):
        values = dict(Total=5, Watched=3, Unwatched=2, InProgress=4)
        result = overview.reconcile(values)
        self.assertEqual({k: result[k] for k in values}, values)
        self.assertEqual(result["Percent"], "60.0%")

    def test_changed_partition_or_impossible_subtotal_is_unavailable(self):
        for total, watched, unwatched in ((0, 1, 0), (5, 3, 3), (5, 1, 2)):
            result = overview.reconcile(dict(Total=total, Watched=watched, Unwatched=unwatched))
            self.assertIsNone(result["Watched"])
            self.assertIsNone(result["Unwatched"])
            self.assertEqual(result["Percent"], "")
        result = overview.reconcile(dict(Total=5, Watched=6, InProgress=7))
        self.assertIsNone(result["Watched"])
        self.assertIsNone(result["InProgress"])

    def test_exact_18_call_plan_no_paging_and_unsupported_not_queried(self):
        calls, progress = [], []
        def execute(query):
            calls.append(json.loads(query))
            return reply(0)
        snapshot, partial = overview.collect(execute, lambda: True, progress.append)
        self.assertFalse(partial)
        self.assertEqual(len(calls), 18)
        self.assertEqual(len(progress), 18)
        self.assertEqual(progress[:4], ["Movies.Total", "Movies.Watched", "Movies.Unwatched", "Movies.InProgress"])
        self.assertEqual(progress[-3:], ["Artists.Total", "Albums.Total", "Songs.Total"])
        self.assertNotIn("MusicVideos.InProgress", progress)
        self.assertEqual(snapshot["MusicVideos"], dict(Total=0, Watched=0, Unwatched=0, Percent=""))
        self.assertEqual(snapshot["Songs"], dict(Total=0, Percent=""))

    def test_partial_failure_does_not_poison_other_entities_or_fake_zero(self):
        def execute(query):
            return '{"id":1,"error":{}}' if json.loads(query)["method"] == "VideoLibrary.GetMovies" else reply(0)
        snapshot, partial = overview.collect(execute, lambda: True, lambda _: None)
        self.assertTrue(partial)
        self.assertIsNone(snapshot["Movies"]["Total"])
        self.assertEqual(snapshot["Episodes"]["Total"], 0)
        snapshot, partial = overview.collect(lambda _: (_ for _ in ()).throw(RuntimeError()),
                                             lambda: True, lambda _: None)
        self.assertTrue(partial)
        self.assertIsNone(snapshot["Songs"]["Total"])

    def test_property_binding_stale_values_clear_and_busy_always_released(self):
        window = WindowProperties()
        window.setProperty(P + "Movies.Total", "987")
        calls = []
        def execute(query):
            self.assertEqual(window.getProperty(P + "Busy"), "true")
            self.assertEqual(window.getProperty(P + "Movies.Total"), overview.UNAVAILABLE)
            calls.append(query)
            return reply(0)
        overview.run(window, execute, lambda: True)
        self.assertEqual(len(calls), 18)
        self.assertEqual(window.getProperty(P + "Status"), "ready")
        self.assertEqual(window.getProperty(P + "Movies.Total"), "0")
        self.assertEqual(window.getProperty(P + "MusicVideos.InProgress"), overview.UNAVAILABLE)
        self.assertEqual(window.getProperty(P + "Movies.Percent"), "")
        self.assertFalse(window.getProperty(P + "Busy"))
        self.assertFalse(window.getProperty(P + "Progress"))
        overview.run(window, lambda _: "{}", lambda: True)
        self.assertEqual(window.getProperty(P + "Status"), "partial")
        self.assertEqual(window.getProperty(P + "Movies.Total"), overview.UNAVAILABLE)

    def test_busy_guard_and_inactive_start_do_not_dispatch(self):
        window = WindowProperties()
        def forbidden(_):
            self.fail("unexpected query")
        overview.run(window, forbidden, lambda: False)
        self.assertEqual(window.values, {})
        window.setProperty(P + "Busy", "true")
        overview.run(window, forbidden, lambda: True)
        self.assertEqual(window.values, {P + "Busy": "true"})

    def test_locked_non_master_clears_old_counts_without_any_query(self):
        window = WindowProperties()
        window.setProperty(P + "Movies.Total", "99")
        overview.run(window, lambda _: self.fail("locked aggregate query"), lambda: True, allowed=False)
        self.assertEqual(window.getProperty(P + "Status"), "restricted")
        self.assertEqual(window.getProperty(P + "Movies.Total"), overview.UNAVAILABLE)
        self.assertFalse(window.getProperty(P + "Busy"))
        source = ADAPTER.read_text()
        self.assertIn('xbmc.getCondVisibility("System.HasLocks")', source)
        self.assertIn('xbmc.getCondVisibility("System.IsMaster")', source)

    def test_leaving_stops_between_calls_and_never_publishes_partial_snapshot(self):
        window, calls = WindowProperties(), []
        def execute(query):
            calls.append(query)
            return reply(20)
        overview.run(window, execute, lambda: len(calls) < 1)
        self.assertEqual(len(calls), 1)
        self.assertEqual(window.getProperty(P + "Status"), "interrupted")
        self.assertEqual(window.getProperty(P + "Movies.Total"), overview.UNAVAILABLE)
        self.assertFalse(window.getProperty(P + "Busy"))


class SourceBindings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.window = ET.parse(WINDOW).getroot()
        cls.labels = ET.parse(ROOT / "1080i/Includes_Labels.xml").getroot()
        cls.settings = ET.parse(ROOT / "1080i/SkinSettings.xml").getroot()

    def control(self, number):
        return self.window.find(".//control[@id='%s']" % number)

    def test_custom_window_and_exact_script_path_only_on_open_and_refresh(self):
        self.assertEqual(self.window.attrib, {"id": "1142"})
        self.assertEqual(overview.WINDOW_ID, 10000 + int(self.window.get("id")))
        self.assertEqual(self.window.find("defaultcontrol").attrib, {})
        self.assertEqual(self.window.findtext("defaultcontrol"), "50")
        action = "RunScript(special://skin/resources/library_overview.py)"
        self.assertEqual([n.text for n in self.window.findall("onload")], [action, "SetFocus(73)"])
        self.assertEqual(self.window.findall("onload")[1].attrib,
                         {"condition": "Window.Previous(Custom_1143_LibraryMaintenance.xml)"})
        refresh = self.control(70).find("onclick")
        self.assertEqual(refresh.text, action)
        self.assertEqual(refresh.get("condition"), "!String.IsEqual(Window.Property(Aura.Library.Busy),true)")
        self.assertIsNone(self.control(70).find("enable"))
        self.assertEqual(ET.tostring(self.window, encoding="unicode").count("RunScript("), 2)
        self.assertEqual(self.window.findall("onunload"), [])

    def test_settings_reachability_and_ordered_return_after_default_focus_reset(self):
        entry = self.settings.find(".//control[@id='9618']")
        self.assertEqual(entry.findtext("label"), "$LOCALIZE[31979]")
        self.assertEqual(entry.findtext("visible"), "Integer.IsEqual(Window.Property(CurrentFocus),9006)")
        self.assertEqual(entry.findtext("include"), "Defs_Settings_Button")
        self.assertEqual([n.text for n in entry.findall("onclick")], ["ActivateWindow(1142)"])
        self.assertIsNone(entry.find("enable"))
        children = list(self.settings)
        reset = next(i for i, n in enumerate(children) if n.tag == "include" and n.text == "Defs_Settings_OnLoad")
        restore = [n for n in self.settings.findall("onload") if n.get("condition") == "Window.Previous(Custom_1142_LibraryOverview.xml)"]
        self.assertEqual([n.text for n in restore], ["SetProperty(CurrentFocus,$NUMBER[9006])", "SetFocus(9618)"])
        self.assertTrue(all(children.index(n) > reset for n in restore))
        # Topbar includes the unchanged SkinSettings route; no new Home/saved shortcut.
        items = ET.parse(ROOT / "1080i/Includes_Items.xml").getroot()
        self.assertEqual(items.find("include[@name='Items_Settings']/content/item[@id='4']/onclick").text,
                         "ReplaceWindow(SkinSettings)")
        self.assertEqual(self.control(71).findtext("onclick"), "Action(Back)")
        self.assertEqual(self.window.findall(".//onback"), [])

    def test_native_row_actions_recent_navigation_and_return_not_replace_or_play(self):
        rows = self.control(50).findall("content/item")
        expected = ["ActivateWindow(Videos,videodb://movies/titles/,return)",
                    "ActivateWindow(Videos,videodb://tvshows/titles/,return)",
                    "ActivateWindow(Videos,videodb://tvshows/titles/-1/-1/,return)",
                    "ActivateWindow(Videos,videodb://musicvideos/titles/,return)", "noop",
                    "ActivateWindow(Music,musicdb://albums/,return)",
                    "ActivateWindow(Music,musicdb://songs/,return)"]
        self.assertEqual([n.findtext("onclick") for n in rows], expected)
        self.assertEqual(self.control(72).findtext("onclick"),
                         "ActivateWindow(Videos,videodb://recentlyaddedepisodes/,return)")
        self.assertEqual(self.control(72).findtext("label"), "$LOCALIZE[20387]")
        self.assertIsNone(self.control(50).find("onfocus"))
        self.assertIsNone(self.control(50).find("onclick"))
        self.assertEqual(self.control(50).find("content").attrib, {})

    def test_all_table_metrics_bind_to_adapter_properties_exactly(self):
        for row, entity in zip(self.control(50).findall("content/item"), overview.VIDEO + overview.AUDIO):
            refs = re.findall(r"Window.Property\(([^)]+)\)", row.findtext("label2"))
            expected = list(overview.FIELDS) if entity in overview.VIDEO else ["Total"]
            self.assertEqual(refs, [P + entity + "." + field for field in expected])
        for layout in ("itemlayout", "focusedlayout"):
            self.assertIn("$INFO[ListItem.Label2]", ET.tostring(self.control(50).find(layout), encoding="unicode"))
        variables = {n.get("name"): n for n in self.labels.findall("variable")}
        self.assertIn("LibraryOverview_RowColor", variables)
        status = ET.tostring(variables["LibraryOverview_Status"], encoding="unicode")
        for token in ("restricted", "busy", "partial", "ready", "Progress"):
            self.assertIn(token, status)
        includes = ET.parse(ROOT / "1080i/Includes.xml").getroot()
        self.assertTrue(any(n.get("file") == "Includes_Labels.xml" for n in includes.findall("include")))

    def test_focus_graph_closed_mouse_controls_and_1080i_bounds(self):
        controls = {n.get("id"): n for n in self.window.findall(".//control[@id]")}
        self.assertEqual(set(controls), {"50", "70", "71", "72", "73"})
        for control in controls.values():
            self.assertIsNone(control.find("visible"))
            for direction in ("onleft", "onright", "onup", "ondown"):
                self.assertIn(control.findtext(direction), controls)
            x, y = int(control.findtext("left")), int(control.findtext("top"))
            w, h = int(control.findtext("width")), int(control.findtext("height"))
            self.assertLessEqual(x + w, 1920)
            self.assertLessEqual(y + h, 1080)
        self.assertEqual(len(self.control(50).findall("content/item")) * 80, 560)

    def test_read_only_no_provider_timer_sql_or_external_runtime_import(self):
        xml = ET.tostring(self.window, encoding="unicode")
        for forbidden in ("UpdateLibrary(", "CleanLibrary(", "PlayMedia(", "PlayerControl(",
                          "RunPlugin(", "plugin://", "AlarmClock(", "Container.Refresh", "Skin.Set", "xsp="):
            self.assertNotIn(forbidden.lower(), xml.lower())
        tree = ast.parse(ADAPTER.read_text())
        imports = [alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names]
        self.assertEqual(imports, ["json", "xbmc", "xbmcgui"])
        self.assertEqual([n for n in ast.walk(tree) if isinstance(n, (ast.While, ast.ImportFrom))], [])
        calls = {n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
        self.assertTrue(calls.isdisjoint({"sleep", "waitForAbort", "connect", "executebuiltin", "open"}))
        # Stage 14 admits these exact paths to the proposed private package only;
        # the existing release-candidate ZIP remains frozen.
        pin = (ROOT / "tools/runtime-files.txt").read_text().splitlines()
        for path in ("resources/library_overview.py",
                     "1080i/Custom_1142_LibraryOverview.xml",
                     "1080i/Custom_1143_LibraryMaintenance.xml"):
            self.assertEqual(pin.count(path), 1, path)
        self.assertEqual([path for path in pin if Path(path).suffix == ".py"],
                         ["resources/library_overview.py"])

    def test_new_labels_have_english_fallback_and_no_duplicate_ids(self):
        po = (ROOT / "language/resource.language.en_gb/strings.po").read_text()
        ids = re.findall(r'msgctxt "#(\d+)"', po)
        self.assertEqual(len(ids), len(set(ids)))
        for number in range(31979, 31990):
            self.assertRegex(po, r'msgctxt "#%s"\nmsgid "[^"\n]+"\nmsgstr "[^"\n]+"' % number)
        labels = ET.tostring(self.window, encoding="unicode")
        self.assertIn("$LOCALIZE[31983]", labels)


class MaintenanceBindings(unittest.TestCase):
    """Exact authored actions only. These checks do not emulate Kodi dispatch."""

    GUARD = "!Library.IsScanning + [!System.HasLocks | System.IsMaster]"
    ACTIONS = {
        "10": "UpdateLibrary(video)",
        "20": "UpdateLibrary(music)",
        "11": "ActivateWindow(MediaSettings,source.videos)",
        "21": "ActivateWindow(MediaSettings,source.music)",
        "12": "ActivateWindow(MediaSettings,videolibrary.cleanup)",
        "22": "ActivateWindow(MediaSettings,musiclibrary.cleanup)",
        "30": "ActivateWindow(MediaSettings,library)",
        "80": "Action(Back)",
    }

    @classmethod
    def setUpClass(cls):
        cls.window = ET.parse(MAINTENANCE).getroot()
        cls.controls = {n.get("id"): n for n in cls.window.findall(".//control[@id]")}

    def test_deliberate_separate_entry_and_read_only_overview_open(self):
        window = ET.parse(WINDOW).getroot()
        entry = window.find(".//control[@id='73']")
        self.assertEqual(entry.findtext("label"), "$LOCALIZE[31990]")
        self.assertEqual([n.text for n in entry.findall("onclick")], ["ActivateWindow(1143)"])
        self.assertIsNone(entry.find("enable"))
        self.assertEqual(self.window.attrib, {"id": "1143"})
        self.assertEqual(self.window.findtext("defaultcontrol"), "80")
        self.assertEqual(self.window.find("defaultcontrol").attrib, {})
        self.assertEqual([n.text for n in window.findall("onload")], [
            "RunScript(special://skin/resources/library_overview.py)", "SetFocus(73)"])
        self.assertEqual(window.findall("onload")[1].get("condition"),
                         "Window.Previous(Custom_1143_LibraryMaintenance.xml)")
        # Only entry 73 can launch maintenance. Counts and browse rows stay read-only.
        self.assertEqual([n.text for n in window.iter() if n.text and "1143)" in n.text],
                         ["ActivateWindow(1143)"])

    def test_exact_action_allowlist_and_no_extra_dispatch(self):
        self.assertEqual(set(self.controls), set(self.ACTIONS))
        for number, action in self.ACTIONS.items():
            self.assertEqual([n.text for n in self.controls[number].findall("onclick")], [action])
        self.assertEqual(len(self.window.findall(".//onclick")), len(self.ACTIONS))
        # No lifecycle, focus-triggered, script, plugin or additional action surfaces.
        action_tags = {"onclick", "onleft", "onright", "onup", "ondown"}
        self.assertTrue(all(n.tag in action_tags for n in self.window.iter()
                            if n.tag.startswith("on")))

    def test_scan_and_lock_guards_on_enable_and_dispatch_for_every_entrance(self):
        for number in set(self.ACTIONS) - {"80"}:
            with self.subTest(control=number):
                control = self.controls[number]
                self.assertEqual([n.text for n in control.findall("enable")], [self.GUARD])
                self.assertEqual(control.find("onclick").attrib, {"condition": self.GUARD})
        # Escape must remain available during scans and in restricted sessions.
        self.assertIsNone(self.controls["80"].find("enable"))
        self.assertEqual(self.controls["80"].find("onclick").attrib, {})

    def test_clean_only_navigates_to_native_settings_without_select_or_level_change(self):
        for number, setting in (("12", "videolibrary.cleanup"), ("22", "musiclibrary.cleanup")):
            self.assertEqual([n.text for n in self.controls[number].findall("onclick")],
                             ["ActivateWindow(MediaSettings,%s)" % setting])
        xml = ET.tostring(self.window, encoding="unicode").lower()
        self.assertNotRegex(xml, r"\b(?:video|audio)library\.clean\b")
        for token in ("cleanlibrary(",
                      "executejsonrpc", "action(select)", "sendclick", "settingslevel",
                      "setsetting", "skin.set", "runscript(", "runplugin(", "alarmclock(",
                      "container.refresh", "playmedia(", "stoplibrary", "cancel"):
            self.assertNotIn(token, xml)

    def test_operation_state_uses_native_queue_bools_not_progress_or_success(self):
        labels = {n.findtext("label"): n.findtext("visible")
                  for n in self.window.findall(".//control[@type='label']")}
        self.assertEqual(labels["$LOCALIZE[31996]"], "Library.IsScanningVideo")
        self.assertEqual(labels["$LOCALIZE[31997]"], "Library.IsScanningMusic")
        self.assertEqual(labels["$LOCALIZE[31998]"], "!Library.IsScanning")
        self.assertEqual(labels["$LOCALIZE[31999]"], "System.HasLocks + !System.IsMaster")
        xml = ET.tostring(self.window, encoding="unicode").lower()
        for token in ("progress", "success", "percent", "window.property", "setproperty"):
            self.assertNotIn(token, xml)

    def test_focus_graph_back_escape_and_bounded_static_layout(self):
        for control in self.controls.values():
            self.assertEqual(control.get("type"), "button")
            self.assertIsNone(control.find("visible"))
            for direction in ("onleft", "onright", "onup", "ondown"):
                self.assertIn(control.findtext(direction), self.controls)
        # A disabled grid must not trap focus or hide the explicit Back escape.
        self.assertIsNone(self.controls["80"].find("visible"))
        for control in self.window.findall(".//control"):
            x, y = int(control.findtext("left")), int(control.findtext("top"))
            w, h = int(control.findtext("width")), int(control.findtext("height"))
            self.assertGreaterEqual(min(x, y), 0)
            self.assertLessEqual(x + w, 1920)
            self.assertLessEqual(y + h, 1080)

    def test_aura_defaults_supply_selected_focus_and_existing_contrast_is_preserved(self):
        defaults = ET.parse(ROOT / "1080i/Defaults.xml").getroot()
        self.assertEqual(defaults.findtext("default[@type='button']/focusedcolor"), "Selected")
        for window in (ET.parse(WINDOW).getroot(), self.window):
            for control in window.findall(".//control[@type='button']"):
                self.assertIsNone(control.find("focusedcolor"))
                self.assertEqual(control.findtext("textcolor"), "main_fg_100")
                self.assertEqual(control.find("texturefocus").get("colordiffuse"), "$VAR[ColorHighlight]")

    def test_localized_safety_text_and_no_untranslated_or_success_claims(self):
        po = (ROOT / "language/resource.language.en_gb/strings.po").read_text()
        entries = dict(re.findall(r'msgctxt "#(\d+)"\nmsgid "([^"\n]+)"\nmsgstr "[^"\n]+"', po))
        for number in range(31990, 32000):
            self.assertIn(str(number), entries)
            self.assertNotIn(";", entries[str(number)])
        help_text = entries["31995"]
        for phrase in ("Select Clean library there and confirm", "Advanced or Expert",
                       "only the Library category may be focused", "does not change the settings level",
                       "refresh counts after operations"):
            self.assertIn(phrase, help_text)
        self.assertIn("Open settings", entries["31993"])
        self.assertIn("Open settings", entries["31994"])
        for number in ("31996", "31997"):
            self.assertIn("operation active", entries[number])
            self.assertIn("updating or cleaning", entries[number])
        for node in self.window.findall(".//label"):
            self.assertRegex(node.text, r'^\$LOCALIZE\[\d+\]( • \$LOCALIZE\[\d+\])?$')


if __name__ == "__main__":
    unittest.main()
