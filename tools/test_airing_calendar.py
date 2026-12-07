"""Stage 9A source contracts, not Kodi rendering or native date-semantics proof.

Run: python3 -B -m unittest discover -s tools -p 'test_airing_calendar.py' -v
No Kodi/provider imports, deployment, network access or runtime-manifest override.
"""

import ast
import itertools
from pathlib import Path
import re
import unittest
from urllib.parse import parse_qs, urlsplit
import xml.etree.ElementTree as ET

from check_omega import Checks, po_messages, provider_boundary_checks


ROOT = Path(__file__).resolve().parents[1]
WINDOW = "1080i/Custom_1140_AiringCalendar.xml"
TOPBAR = "1080i/Includes_Topbar.xml"
ENABLED = "System.AddonIsEnabled(script.skin.info.service)"
LIBRARY = "Library.HasContent(tvshows)"
UPDATING = "Container(50).IsUpdating"
ROWS = "Integer.IsGreater(Container(50).NumItems,0)"
DAY = "$INFO[Window.Property(Aura.Calendar.Day)]"
PENDING = "Integer.IsGreater(Window.Property(Aura.Calendar.ReturnRow),0)"
RESTORE = "SetFocus(50,$INFO[Window.Property(Aura.Calendar.ReturnRow)],absolute)"
CORRECT = "Control.Move(50,-1)"
BEFORE_LAST = "Integer.IsGreater(Container(50).NumItems,Window.Property(Aura.Calendar.ReturnRow))"
CLEAR = "ClearProperty(Aura.Calendar.ReturnRow)"
VALID = ENABLED + " + !Container(50).IsUpdating + Integer.IsGreater(Container(50).ListItem.Property(tvshowdbid),0)"


def condition(value, state):
    """Only this calendar's boolean grammar; not a Kodi condition evaluator."""
    if not value:
        return True
    atoms = {ENABLED: state.get("enabled", True), LIBRARY: state.get("library", True),
             UPDATING: state.get("updating", False), ROWS: state.get("rows", False),
             PENDING: state.get("pending", False),
             BEFORE_LAST: state.get("num_items", 0) > state.get("return_row", 0)}
    for name, choices in (("Day", ("week", "today", "tomorrow")),
                          ("Retry", ("alternate",))):
        for choice in choices:
            atoms["String.IsEqual(Window.Property(Aura.Calendar.%s),%s)" % (name, choice)] = state.get(name, "") == choice
    for atom, result in atoms.items():
        value = value.replace(atom, str(result))
    value = value.replace("+", " and ").replace("|", " or ")
    value = value.replace("!", " not ").replace("[", "(").replace("]", ")")
    tree = ast.parse(value.strip(), mode="eval")

    def boolean(node):
        if isinstance(node, ast.Constant) and type(node.value) is bool:
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not boolean(node.operand)
        if isinstance(node, ast.BoolOp):
            results = [boolean(child) for child in node.values]
            return all(results) if isinstance(node.op, ast.And) else any(results)
        raise AssertionError("Unmodelled calendar condition: " + ast.dump(node))

    return boolean(tree.body)


class AiringCalendar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.window = ET.parse(ROOT / WINDOW).getroot()
        cls.topbar = ET.parse(ROOT / TOPBAR).getroot()
        cls.variables = {node.get("name"): node for node in cls.topbar.findall("variable")}

    def control(self, number):
        return self.window.find(".//control[@id='%s']" % number)

    def variable(self, name, state):
        for node in self.variables[name].findall("value"):
            if condition(node.get("condition"), state):
                value = (node.text or "").replace(DAY, state.get("Day", ""))
                return re.sub(r"\$VAR\[([^]]+)\]", lambda m: self.variable(m[1], state), value)
        return ""

    def test_all_selected_date_routes_and_both_canonical_retry_orders(self):
        expected = {"week": {"day": ["0"], "days": ["7"]},
                    "today": {"day": ["0"], "days": ["1"]},
                    "tomorrow": {"day": ["1"], "days": ["1"]}}
        expected.update({str(day): {"weekday": [str(day)], "days": ["1"]} for day in range(7)})
        for day, retry in itertools.product(expected, ("normal", "alternate")):
            with self.subTest(day=day, retry=retry):
                url = self.variable("AiringCalendar_Content", {"Day": day, "Retry": retry})
                split = urlsplit(url)
                self.assertEqual((split.scheme, split.netloc, split.path),
                                 ("plugin", "script.skin.info.service", "/"))
                self.assertEqual(parse_qs(split.query), dict(action=["next_aired"], shows=["library"], **expected[day]))
                prefix = ("shows=library&action=next_aired&" if retry == "alternate"
                          else "action=next_aired&shows=library&")
                self.assertTrue(split.query.startswith(prefix))

    def test_disabled_or_empty_library_never_produces_a_request(self):
        for enabled, library, day, retry in itertools.product((False, True), (False, True),
                                                            ("week", "today", "6"), ("normal", "alternate")):
            state = dict(enabled=enabled, library=library, Day=day, Retry=retry)
            self.assertEqual(bool(self.variable("AiringCalendar_Content", state)), enabled and library)

    def test_retry_one_atomic_action_retains_date_and_alternates_urls(self):
        for number in (70, 71):
            self.assertEqual([n.text for n in self.control(number).findall("onclick")],
                             ["SetProperty(Aura.Calendar.Retry,$VAR[AiringCalendar_RetryNext])"])
        for day in ("week", "today", "tomorrow", *map(str, range(7))):
            state = {"Day": day}
            initial = self.variable("AiringCalendar_Content", state)
            state["Retry"] = self.variable("AiringCalendar_RetryNext", state)
            alternate = self.variable("AiringCalendar_Content", state)
            self.assertNotEqual(initial, alternate)
            self.assertEqual(parse_qs(urlsplit(initial).query), parse_qs(urlsplit(alternate).query))
            state["Retry"] = self.variable("AiringCalendar_RetryNext", state)
            self.assertEqual(self.variable("AiringCalendar_Content", state), initial)
        text = ET.tostring(self.window, encoding="unicode") + ET.tostring(self.topbar, encoding="unicode")
        calendar_variables = "".join(ET.tostring(n, encoding="unicode") for name, n in self.variables.items() if name.startswith("AiringCalendar_"))
        for forbidden in ("cache=", "reload=", "AlarmClock(", "Container.Refresh", "RunScript(", "RunPlugin("):
            self.assertNotIn(forbidden, ET.tostring(self.window, encoding="unicode") + calendar_variables)
        self.assertNotIn("Skin.ToggleSetting(Aura.Calendar", text)

    def test_tabs_select_only_not_focus_and_preserve_original_identity(self):
        tabs = self.control(9000)
        items = tabs.findall("content/item")
        self.assertEqual([n.findtext("property") for n in items], ["week", "today", "tomorrow", *map(str, range(7))])
        self.assertEqual([n.findtext("label") for n in items],
                         ["$LOCALIZE[31921]", "$LOCALIZE[33006]", "$LOCALIZE[33007]",
                          *["$LOCALIZE[%s]" % n for n in range(11, 18)]])
        # Focus may complete a pending return, but must never change the date/query.
        self.assertEqual([n.text for n in tabs.findall("onfocus")], [CLEAR, RESTORE, CORRECT, CLEAR])
        for item in items:
            self.assertEqual([n.text for n in item.findall("onclick")],
                             ["SetProperty(Aura.Calendar.Day,%s)" % item.findtext("property"), CLEAR])
        self.assertEqual(self.window.get("id"), "1140")
        self.assertEqual(self.window.findtext("defaultcontrol"), "9000")
        self.assertEqual(self.control(50).find("content").attrib, {"browse": "never"})
        self.assertEqual(self.control(50).findtext("content"), "$VAR[AiringCalendar_Content]")

    def test_selection_native_series_exact_id_return_and_never_playback(self):
        clicks = self.control(50).findall("onclick")
        self.assertEqual(len(clicks), 3)
        self.assertEqual(clicks[0].text, "SetProperty(Aura.Calendar.ReturnRow,$INFO[Container(50).CurrentItem])")
        self.assertEqual(clicks[0].get("condition"), VALID + " + Integer.IsGreater(Container(50).CurrentItem,0)")
        self.assertEqual(clicks[1].text, "ActivateWindow(videos,videodb://tvshows/titles/$INFO[Container(50).ListItem.Property(tvshowdbid)]/,return)")
        self.assertEqual(clicks[1].get("condition"), VALID)
        self.assertEqual((clicks[2].text, clicks[2].attrib), ("noop", {}))
        # The ID is provider-owned: 2.0.2 assigns VideoLibrary's numeric tvshowid,
        # not external IDs/names. No independent arbitrary-string parser in XML.
        self.assertEqual(self.window.find("onload").get("condition"), "String.IsEmpty(Window.Property(Aura.Calendar.Day))")
        self.assertEqual(self.window.findall("onunload"), [])
        self.assertNotEqual(self.window.find("defaultcontrol").get("always"), "true")
        text = ET.tostring(self.window, encoding="unicode")
        for forbidden in ("PlayMedia(", "PlayerControl(", "Resume", "RunPlugin(", "RunScript(", "FileNameAndPath])"):
            self.assertNotIn(forbidden, text)
        self.assertNotIn("ListItem.Label]", ET.tostring(self.control(50), encoding="unicode"))

    def test_rows_separate_show_episode_numbers_dates_and_schedule_identity(self):
        for layout in ("itemlayout", "focusedlayout"):
            node = self.control(50).find(layout)
            labels = [n.text for n in node.iter("label")]
            self.assertIn("$INFO[ListItem.TVShowTitle]", labels)
            self.assertIn("$INFO[ListItem.Title]", labels)
            self.assertIn("$LOCALIZE[20373] $INFO[ListItem.Season] • $LOCALIZE[20359] $INFO[ListItem.Episode]", labels)
            self.assertIn("$LOCALIZE[31973] • $INFO[ListItem.Property(airday)]$INFO[ListItem.Property(airdate), • ,]", labels)
            self.assertIn("$VAR[AiringCalendar_ItemArt]", [n.text for n in node.iter("texture")])
        text = ET.tostring(self.window, encoding="unicode")
        self.assertIn("$INFO[Container(50).ListItem.Plot]", text)
        self.assertIn("$INFO[Container(50).ListItem.Property(airdatelong)]", text)
        self.assertNotIn("airtime", text.lower())
        self.assertNotIn("Premiered", text)

    def test_info_preview_guards_only_play_series_and_mutable_actions(self):
        from test_media_information import TVContract

        class InfoContract(TVContract):
            def condition(self, text):
                if re.fullmatch(r"Control.IsEnabled\(\d+\)", text):
                    return self.core_enabled
                if text in ("Window.IsVisible(musicinformation)",
                            "Window.IsVisible(songinformation)"):
                    return False
                return super().condition(text)

        calendar = "Custom_1140_AiringCalendar.xml"
        guard = "!Window.IsVisible(%s)" % calendar
        f = InfoContract("episode")
        icons = {"play3.png", "folder.png", "userrating.png", "paintbrush.png",
                 "pictures.png", "paintbrush2.png", "paintbucket3.png", "update.png"}
        targets = [item for item in f.items
                   if item.findtext("icon").rsplit("/", 1)[-1] in icons
                   and item.findtext("label") != "$VAR[Aura_MusicContext]"]
        self.assertEqual(len(targets), 8)
        for item in f.items:
            predicates = [node.text for node in item.findall("visible")]
            self.assertEqual(predicates.count(guard), int(item in targets), item.findtext("label"))
            self.assertEqual(sum(calendar in text for text in predicates), int(item in targets))
        plot = next(item for item in f.items if item.findtext("label") == "$LOCALIZE[207]")
        self.assertEqual(plot.findall("visible"), [])
        self.assertEqual([node.text for node in plot.findall("onclick")], ["SetFocus(9601)"])

        # Model authored predicates only: core can enable actions even with no
        # episode DBID. The underlying window, not the modal/focused row, gates.
        for shown, dbid, enabled, kiosk, enrichment in itertools.product(
                (False, True), ("", "31"), (False, True), (False, True), (False, True)):
            f.visible = {calendar} if shown else set()
            f.labels["ListItem.DBID"] = dbid
            f.core_enabled = enabled
            f.settings = ({"global.kioskmode"} if kiosk else set()) | (
                {"Aura.OnlineEnrichment"} if enrichment else set())
            for item in targets:
                predicates = [node.text for node in item.findall("visible")]
                original = all(f.condition(text) for text in predicates if text != guard)
                actual = all(f.condition(text) for text in predicates)
                self.assertEqual(actual, original and not shown,
                                 (item.findtext("label"), shown, dbid, enabled, kiosk, enrichment))
                if enabled and not kiosk and enrichment:
                    self.assertEqual(actual, not shown)

    def test_calendar_art_precedence_context_and_texture_fallback(self):
        widgets = ET.parse(ROOT / "1080i/Includes_Widgets.xml").getroot()
        for name, context, count in (("AiringCalendar_ItemArt", "ListItem", 2),
                                     ("AiringCalendar_SelectedArt", "Container(50).ListItem", 1)):
            with self.subTest(variable=name):
                variables = widgets.findall("variable[@name='%s']" % name)
                self.assertEqual(len(variables), 1)
                self.assertEqual(
                    [(node.get("condition"), node.text) for node in variables[0].findall("value")],
                    [("!String.IsEmpty(%s.Art(%s))" % (context, art),
                      "$INFO[%s.Art(%s)]" % (context, art))
                     for art in ("thumb", "landscape", "fanart", "poster")])
                textures = [node for node in self.window.iter("texture")
                            if node.text == "$VAR[%s]" % name]
                self.assertEqual(len(textures), count)
                for texture in textures:
                    self.assertEqual(texture.attrib,
                                     {"background": "true", "fallback": "DefaultTVShows.png"})

    def test_status_branch_partition_and_localized_neutral_wording(self):
        statuses = {number: self.window.find(".//control[label='$LOCALIZE[%s]']/visible" % number).text
                    for number in (31975, 31978, 31929, 31972)}
        for enabled, library, updating, rows in itertools.product((False, True), repeat=4):
            state = dict(enabled=enabled, library=library, updating=updating, rows=rows)
            shown = {number for number, predicate in statuses.items() if condition(predicate, state)}
            expected = ({31978} if not enabled else {31972} if not library else
                        {31929} if updating else set() if rows else {31975})
            self.assertEqual(shown, expected, state)
        messages, duplicates = po_messages((ROOT / "language/resource.language.en_gb/strings.po").read_bytes())
        self.assertFalse(duplicates)
        self.assertEqual(messages[31975], "No schedule results, or schedule unavailable.")
        self.assertIn("Skin Info Service", messages[31978])
        self.assertIn("do not indicate playable availability", messages[31976])
        self.assertIn("earlier airings", messages[31977])
        for number in range(31972, 31979):
            self.assertTrue(messages[number])
        for ref in re.findall(r"\$LOCALIZE\[(31\d+)\]", ET.tostring(self.window, encoding="unicode")):
            self.assertTrue(messages[int(ref)])
        # US English explicitly uses the same neutral text. German uses the
        # UK English fallback until these fresh IDs have a reviewed translation.
        us, _ = po_messages((ROOT / "language/resource.language.en_us/strings.po").read_bytes())
        de, _ = po_messages((ROOT / "language/resource.language.de_de/strings.po").read_bytes())
        self.assertEqual({i: us.get(i) for i in range(31972, 31979)},
                         {i: messages[i] for i in range(31972, 31979)})
        self.assertFalse(set(range(31972, 31979)) & de.keys())

    def test_focus_edges_all_states_and_retry_mouse_target(self):
        for enabled, library, updating, rows, pending in itertools.product((False, True), repeat=5):
            state = dict(enabled=enabled, library=library, updating=updating, rows=rows, pending=pending)
            targets = [n.text for n in self.control(9000).findall("ondown") if condition(n.get("condition"), state)]
            expected = "9000" if not enabled or not library else "50" if rows and not updating else "71" if pending else "70"
            self.assertEqual(targets, [expected], state)
            holding = enabled and library and pending and (updating or not rows)
            self.assertEqual(condition(self.control(71).findtext("visible"), state), holding)
            self.assertEqual(condition(self.control(70).findtext("visible"), state), enabled and library and not holding)
        ids = {n.get("id") for n in self.window.iter("control") if n.get("id")} | {"300"}
        for node in self.window.iter():
            if node.tag in ("onup", "ondown", "onleft", "onright", "onback", "pagecontrol") and (node.text or "").isdigit():
                self.assertIn(node.text, ids)
        self.assertEqual(self.control(50).findtext("onright"), "60")
        self.assertEqual(self.control(60).findtext("onright"), "70")
        self.assertEqual(self.control(70).get("type"), "button")
        self.assertTrue(self.control(70).findtext("label"))

    def test_return_handoff_events_are_bounded_and_empty_result_remains_usable(self):
        loads = self.window.findall("onload")
        self.assertEqual([n.text for n in loads],
                         ["SetProperty(Aura.Calendar.Day,week)", CLEAR, "SetFocus(71)", RESTORE, CORRECT, CLEAR])
        for number in (70, 71):
            self.assertEqual(self.control(number).get("type"), "button")
        for tag in ("left", "top", "width", "height", "label", "font", "texturefocus", "texturenofocus"):
            normal, holding = self.control(70).find(tag), self.control(71).find(tag)
            self.assertEqual((normal.text, normal.attrib), (holding.text, holding.attrib))
        for edge in ("onup", "ondown", "onleft", "onright", "onback"):
            self.assertEqual([(n.text, n.attrib) for n in self.control(71).findall(edge)],
                             [(CLEAR, {}), ("SetFocus(9000)", {})])
        # Source predicate truth table, not a native event/rendering emulator.
        for enabled, library, updating, rows, pending in itertools.product((False, True), repeat=5):
            state = dict(enabled=enabled, library=library, updating=updating, rows=rows, pending=pending)
            ready = enabled and library and rows and not updating and pending
            unsupported = not enabled or not library
            held = enabled and library and pending and (updating or not rows)
            selected = lambda nodes: [n.text for n in nodes if condition(n.get("condition"), state)]
            self.assertEqual(selected(loads[1:]),
                             ([CLEAR] if unsupported else [RESTORE, CLEAR] if ready else ["SetFocus(71)"] if held else []), state)
            self.assertEqual(selected(self.control(9000).findall("onfocus")),
                             [CLEAR] if unsupported else [RESTORE, CLEAR] if ready else [], state)
        # ReturnRow has one writer, local scope, and no persisting skin setting.
        writers = [n for n in self.window.iter() if (n.text or "").startswith("SetProperty(Aura.Calendar.ReturnRow,")]
        self.assertEqual(writers, [self.control(50).find("onclick")])
        for node in self.window.iter():
            if "ReturnRow" in (node.text or ""):
                self.assertNotIn("Skin.", node.text)

    def test_return_row_correction_guard_first_middle_last_and_truncated(self):
        ready = PENDING + " + " + ENABLED + " + " + LIBRARY + " + " + ROWS + " + !" + UPDATING
        for nodes in (self.window.findall("onload"), self.control(9000).findall("onfocus")):
            restore_index = next(i for i, node in enumerate(nodes) if node.text == RESTORE)
            self.assertEqual([(n.text, n.get("condition")) for n in nodes[restore_index:]],
                             [(RESTORE, ready), (CORRECT, ready + " + " + BEFORE_LAST), (CLEAR, ready)])
            move = nodes[restore_index + 1]
            # Source guard/model only: SetFocus takes a zero-based index and
            # clamps; CurrentItem captured a positive one-based ordinal.
            for name, row, count, expected_move in (
                    ("first", 1, 4, True), ("middle", 2, 4, True),
                    ("last", 4, 4, False), ("truncated", 4, 2, False),
                    ("singleton", 1, 1, False), ("empty", 4, 0, False)):
                for enabled, library, updating, pending in itertools.product((False, True), repeat=4):
                    with self.subTest(event=move.tag, case=name, enabled=enabled,
                                      library=library, updating=updating, pending=pending):
                        state = dict(enabled=enabled, library=library, updating=updating,
                                     pending=pending, rows=count > 0, num_items=count, return_row=row)
                        moved = condition(move.get("condition"), state)
                        self.assertEqual(moved, expected_move and enabled and library and not updating and pending)
                        if enabled and library and not updating and pending and count:
                            selected_ordinal = min(row + 1, count) - int(moved)
                            self.assertEqual(selected_ordinal, min(row, count))

    def test_authored_provider_boundaries_remain_enabled(self):
        checks = Checks()
        provider_boundary_checks(checks, {WINDOW: self.window, TOPBAR: self.topbar})
        self.assertTrue(all(item["passed"] for item in checks.results), checks.results)

    def test_existing_calendar_settings_buttons(self):
        settings = ET.parse(ROOT / "1080i/SkinSettings.xml").getroot()
        for number in (9616, 9814):
            with self.subTest(control=number):
                buttons = settings.findall(".//control[@id='%s']" % number)
                self.assertEqual(len(buttons), 1)
                button = buttons[0]
                self.assertEqual(button.get("type"), "button")
                for tag, expected in (("enable", ENABLED),
                                      ("label", "$LOCALIZE[31920]"),
                                      ("onclick", "ActivateWindow(1140)")):
                    self.assertEqual([(node.text, node.attrib) for node in button.findall(tag)],
                                     [(expected, {})], tag)

    def test_exact_optional_shortcut_and_no_calendar_home_defaults(self):
        overrides = ET.parse(ROOT / "shortcuts/overrides.xml").getroot()
        group = overrides.find("groupings/node[@label='32029']")
        self.assertIsNotNone(group)
        optional = group.findall("shortcut[@label='$LOCALIZE[31920]']")
        self.assertEqual(len(optional), 1)
        shortcut = optional[0]
        self.assertEqual(shortcut.attrib, {"label": "$LOCALIZE[31920]", "type": "32010",
                                          "icon": "special://skin/extras/icons/tvguide.png"})
        self.assertEqual(shortcut.text, "ActivateWindow(1140)")
        self.assertEqual(list(shortcut), [])
        # Only this chooser entry is opt-in. Check Home and every bundled
        # shortcut/default definition without depending on a Git checkout.
        group.remove(shortcut)
        roots = [("shortcuts/overrides.xml", overrides),
                 ("1080i/Home.xml", ET.parse(ROOT / "1080i/Home.xml").getroot())]
        roots.extend((path.relative_to(ROOT).as_posix(), ET.parse(path).getroot())
                     for path in sorted((ROOT / "shortcuts").glob("*.xml"))
                     if path.name != "overrides.xml")
        calendar_reference = re.compile(
            r"calendar|next[_. -]?aired|(?<!\d)1140(?!\d)|(?<!\d)31920(?!\d)", re.I)
        for path, root in roots:
            with self.subTest(path=path):
                self.assertNotRegex(ET.tostring(root, encoding="unicode"), calendar_reference)

    def test_calendar_provider_specific_settings_action(self):
        items = ET.parse(ROOT / "1080i/Includes_Items.xml").getroot()
        includes = items.findall("include[@name='Items_AiringCalendar']")
        self.assertEqual(len(includes), 1)
        settings = includes[0].findall("content/item[label='$LOCALIZE[10140]']")
        self.assertEqual(len(settings), 1)
        self.assertEqual([(node.text, node.attrib) for node in settings[0].findall("onclick")],
                         [("Addon.OpenSettings(script.skin.info.service)", {"condition": ENABLED})])
        self.assertEqual(settings[0].findtext("visible"), "!Skin.HasSetting(global.kioskmode)")

    def test_modified_old_calendar_strings_locale_parity(self):
        locales = {}
        for locale in ("en_gb", "en_us"):
            data = (ROOT / ("language/resource.language.%s/strings.po" % locale)).read_bytes()
            messages, duplicates = po_messages(data)
            self.assertFalse(duplicates, locale)
            # Validate msgid as well as msgstr using the same singular-PO parser.
            source_messages, source_duplicates = po_messages(
                re.sub(rb'(?m)^(msgid|msgstr)(?=\s)',
                       lambda match: b'msgstr' if match[1] == b'msgid' else b'msgid', data))
            self.assertFalse(source_duplicates, locale)
            locales[locale] = (source_messages, messages)
        # These legacy IDs need locale parity, not the fresh IDs' neutral
        # wording (which is independently checked above).
        for number in (31922, 31926, 31927, 31928):
            for field, gb, us in zip(("msgid", "msgstr"), locales["en_gb"], locales["en_us"]):
                with self.subTest(string=number, field=field):
                    self.assertTrue(gb.get(number))
                    self.assertEqual(us.get(number), gb[number])


if __name__ == "__main__":
    unittest.main()
