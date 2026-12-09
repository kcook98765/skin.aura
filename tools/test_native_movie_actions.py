import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

XML = Path(__file__).resolve().parents[1] / "1080i"

def load(name):
    return ET.parse(XML / name).getroot()

def params(node):
    return {item.attrib["name"]: item.get("value") for item in node.findall("param")}

class NativeMovieActionTests(unittest.TestCase):
    def test_movie_info_dispatches_native_omega_control_ids(self):
        dialog = load("DialogVideoInfo.xml")
        items = load("Includes_Items.xml").find("include[@name='Items_Info']/content")
        for control_id, caption in ((14, 40000), (15, 40211)):
            with self.subTest(control_id=control_id):
                control = dialog.findall(f".//control[@id='{control_id}']")
                self.assertEqual(len(control), 1)
                self.assertEqual(control[0].findtext("label"), f"$LOCALIZE[{caption}]")
                self.assertEqual(control[0].findtext("include"), "Defs_Hidden_Button")
                self.assertIsNone(control[0].find("onclick"))
                item = [n for n in items.findall("item") if n.findtext("onclick") == f"SendClick({control_id})"]
                self.assertEqual(len(item), 1)
                self.assertEqual(item[0].findtext("visible"),
                    f"$EXP[Aura.NativeMovieAssets] + Control.IsEnabled({control_id})")

    def test_management_scope_is_local_movie_and_not_kiosk(self):
        terms = load("Includes_Labels.xml").find("expression[@name='Aura.NativeMovieAssets']").text
        for term in ("$EXP[Aura.MovieSubject]", "Integer.IsGreater(Window(movieinformation).Property(Aura.Info.DBID),0)",
                     "!$EXP[Aura.PersonDiscovery]", "!Window.IsVisible(Custom_1140_AiringCalendar.xml)",
                     "!Skin.HasSetting(global.kioskmode)"):
            self.assertIn(term, terms)

    def test_similar_and_image_rows_skip_removed_studio_slot(self):
        dialog = load("DialogVideoInfo.xml")
        rows = [params(n) for n in dialog.findall(".//include[@content='Object_VideoInfo_CastList']")]
        similar = [row for row in rows if row.get("id") == "9502"]
        images = [row for row in rows if row.get("id") == "9504"]
        self.assertEqual(len(similar), 2)
        self.assertTrue(all(row["ondown"] == "9504" for row in similar))
        self.assertEqual(len(images), 1)
        self.assertEqual(images[0]["onup"], "9502")
        self.assertNotIn("9503", ET.tostring(dialog, encoding="unicode"))
        self.assertIsNone(dialog.find(".//control[@id='9006']"))

