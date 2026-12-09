"""Static tests for Kodi 21's PVR labels and playback flag inputs."""

from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET


XML = Path(__file__).resolve().parents[1] / "1080i"
PARAM = re.compile(r"\$PARAM\[([a-z_]+)\]")


def params(node, attribute="value"):
    return {p.get("name"): p.get(attribute) for p in node.findall("param")}


def expand(value, bindings):
    return PARAM.sub(lambda match: bindings[match[1]], value)


class OmegaPvrOsdPaths(unittest.TestCase):
    def setUp(self):
        root = ET.parse(XML / "Includes_Object.xml")
        self.flags = root.find("include[@name='Object_Flags']")
        self.content = root.find("include[@name='Object_Flags_Content']")
        self.forwarders = self.flags.findall("definition/include[@content='Object_Flags_Content']")
        self.resolution = self.visibility("resolution")
        self.hdr = self.visibility("/HDR.png")

    def visibility(self, art):
        return next(c.findtext("visible") for c in self.content.findall(".//control[@type='image']")
                    if art in (c.findtext("texture") or ""))

    def expanded(self, visible, outer, forwarder):
        caller = params(self.flags, "default") | outer
        actual = {name: expand(value, caller) for name, value in params(forwarder).items()}
        return expand(visible, params(self.content, "default") | actual)

    def test_no_removed_channel_number_label(self):
        for name, expected in (("Includes_View_List.xml", 2), ("Includes_Widgets.xml", 6)):
            root = ET.parse(XML / name)
            xml = ET.tostring(root.getroot(), encoding="unicode")
            self.assertNotRegex(xml, r"ListItem\.ChannelNumber\b")
            # Protect both row states and both visible/focused widget item layouts.
            hits = [n.text for n in root.iter()
                    if n.text and "ListItem.ChannelNumberLabel" in n.text]
            self.assertGreaterEqual(len(hits), expected)
            if name == "Includes_View_List.xml":
                self.assertEqual(hits.count(
                    "$INFO[ListItem.ChannelNumberLabel,,. ]$INFO[ListItem.ChannelName,,]"), 2)
            else:
                self.assertEqual(sum("String.IsEmpty(ListItem.ChannelNumberLabel)" in text
                                     for text in hits), 6)

    def test_all_four_video_osd_callers_use_playing_paths(self):
        root = ET.parse(XML / "Includes_OSD.xml")
        callers = root.findall(".//include[@content='Object_Flags']")
        self.assertEqual(len(callers), 4)
        self.assertEqual(len(self.forwarders), 2)
        colors = {params(n)["directory"]: n for n in self.forwarders}
        for node in callers:
            caller = params(node)
            with self.subTest(caller=node.attrib, align=caller["align"]):
                self.assertEqual(caller["source"], "VideoPlayer.")
                self.assertEqual(caller["folder_path"], "Player.Folderpath")
                self.assertEqual(caller["filename_and_path"], "Player.FilenameAndPath")
                forwarder = colors[caller["directory"]]
                self.assertEqual(self.expanded(self.resolution, caller, forwarder),
                    "!String.IsEmpty(VideoPlayer.VideoResolution) + "
                    "!String.StartsWith(Player.Folderpath,videodb://movies/sets)")
                hdr = self.expanded(self.hdr, caller, forwarder)
                match = re.fullmatch(r"String.Contains\(([\w.]+),(HDR)\)", hdr)
                self.assertIsNotNone(match)
                for files, expected in (
                    ({"Player.FilenameAndPath": "/playing/Feature.HDR.mkv",
                      "ListItem.FileNameAndPath": "/selected/Ordinary.mkv"}, True),
                    ({"Player.FilenameAndPath": "/playing/Ordinary.mkv",
                      "ListItem.FileNameAndPath": "/selected/Feature.HDR.mkv"}, False),
                ):
                    self.assertEqual(match[2].lower() in files[match[1]].lower(), expected)

    def test_library_and_explicit_container_defaults_remain_selected_item(self):
        for forwarder in self.forwarders:
            for container in ("", "Container(99)."):
                with self.subTest(container=container, forwarder=forwarder.attrib):
                    caller = {"container": container}
                    self.assertIn(f"!String.StartsWith({container}ListItem.Path,",
                                  self.expanded(self.resolution, caller, forwarder))
                    self.assertEqual(self.expanded(self.hdr, caller, forwarder),
                                     f"String.Contains({container}ListItem.FileNameAndPath,HDR)")


if __name__ == "__main__":
    unittest.main()
