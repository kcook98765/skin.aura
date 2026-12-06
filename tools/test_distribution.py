"""Stage 14 offline distribution contracts, not release/native acceptance."""

from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

from build_omega import ROOT, build
from omega_common import Source, VERSION, git, RUNTIME_REVIEW_ADDITIONS


class DistributionContracts(unittest.TestCase):
    def test_current_package_roundtrip_and_determinism(self):
        source = Source(ROOT)
        with tempfile.TemporaryDirectory(prefix="aura-stage14-", dir="/tmp") as temporary:
            parent = Path(temporary)
            one = build(source, parent / "one")
            two = build(Source(ROOT), parent / "two")
            self.assertEqual(one, two)
            self.assertEqual(one["file_count"], 1309)
            self.assertEqual(one["addon"]["version"], VERSION)
            self.assertEqual(one["zip"]["name"], f"skin.aura-{VERSION}-omega-private.zip")
            with zipfile.ZipFile(parent / "one" / one["zip"]["name"]) as archive:
                members = {name.removeprefix("skin.aura/") for name in archive.namelist()
                           if not name.endswith("/")}
                self.assertEqual(members, set(source.files))
                self.assertNotIn("README", members)
                self.assertIn("README.md", members)
                self.assertEqual({n for n in members if n.endswith(".py")},
                                 {"resources/library_overview.py"})
                self.assertFalse(any(n.startswith(("docs/", "tools/", "private/", "evidence/")) for n in members))

    def test_public_release_and_safety_facts(self):
        readme = (ROOT / "README.md").read_text()
        for phrase in ("2.1.1 ALPHA", "2.2.0 BETA", "2.2.1 artwork candidate (not yet published)",
                       "21.3", "5.17.0", "repository.ai.kodi-0.1.1.zip",
                       "tid=328558", "tid=388999", "Estuary", "original artwork"):
            self.assertIn(phrase, readme)
        self.assertNotRegex(readme, r"!\[[^\]]*\]\([^)]*screenshot")
        self.assertRegex(readme, r"\A# [^\n]+\n\n!\[[^\]]+\]\(fanart\.jpg\)")

    def test_manifest_changes_cover_version_python_floor_forum_and_removed_screenshots(self):
        current = ET.parse(ROOT / "addon.xml").getroot()
        original = ET.fromstring(git(ROOT, "show", "145687548eee42efa8f84c65665f8b4eb4f9412e:addon.xml"))
        self.assertEqual(current.get("version"), VERSION)
        python = current.find("./requires/import[@addon='xbmc.python']")
        self.assertEqual(python.attrib, {"addon": "xbmc.python", "version": "3.0.1"})
        current.find("requires").remove(python)
        current.set("version", original.get("version"))
        metadata = "extension[@point='xbmc.addon.metadata']"
        forum, = current.findall(f"{metadata}/forum")
        self.assertEqual(forum.text, "https://forum.kodi.tv/showthread.php?tid=389836")
        forum.text = original.findtext(f"{metadata}/forum")
        self.assertFalse(current.findall(".//screenshot"))
        assets = original.find(".//assets")
        self.assertEqual(len(assets.findall("screenshot")), 5)
        for screenshot in assets.findall("screenshot"):
            assets.remove(screenshot)
        ET.indent(current)
        ET.indent(original)
        self.assertEqual(ET.tostring(current), ET.tostring(original))

    def test_anchor_to_actual_campaign_membership_is_exact(self):
        # Use Git's actual add/delete records, independently of the builder's
        # historical predicate (which deliberately excludes all Python).
        paths = set(git(ROOT, "diff", "--no-renames", "--diff-filter=A", "--name-only",
                        "2402785e7f5e16184955a5bc1f1e92ef666fb7da", "HEAD", "--",
                        "1080i", "resources", "fonts").decode().splitlines())
        self.assertEqual(paths, RUNTIME_REVIEW_ADDITIONS - {"README.md", "THIRD-PARTY-NOTICES.txt"})


if __name__ == "__main__":
    unittest.main()
