"""Stage 14 offline distribution contracts, not release/native acceptance."""

import hashlib
from pathlib import Path
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

from build_omega import ROOT, build
from omega_common import Source, VERSION, git, RUNTIME_REVIEW_ADDITIONS


class DistributionContracts(unittest.TestCase):
    def test_current_package_roundtrip_determinism_and_notices(self):
        source = Source(ROOT)
        inherited = {
            "fonts/Apache-2.0.txt", "fonts/Roboto-Regular-LineSpacingMod-NOTICE.txt",
            "resources/ICONMONSTR-LICENSE.txt", "resources/LEGACY-ASSET-NOTICES.txt",
        }
        all_notices = inherited | {"LICENSE.txt", "THIRD-PARTY-NOTICES.txt"} | {
            name for name in source.original_files
            if name.startswith("fonts/") and Path(name).suffix.lower() in {".txt", ".pdf"}
        }
        with tempfile.TemporaryDirectory(prefix="aura-stage14-", dir="/tmp") as temporary:
            parent = Path(temporary)
            one = build(source, parent / "one")
            two = build(Source(ROOT), parent / "two")
            self.assertEqual(one, two)
            self.assertEqual(one["file_count"], 1810)
            self.assertEqual(one["addon"]["version"], VERSION)
            self.assertIn("stage14-private", one["zip"]["name"])
            with zipfile.ZipFile(parent / "one" / one["zip"]["name"]) as archive:
                members = {name.removeprefix("skin.aura/") for name in archive.namelist()
                           if not name.endswith("/")}
                self.assertEqual(members, set(source.files))
                self.assertNotIn("README", members)
                self.assertIn("README.md", members)
                self.assertEqual({n for n in members if n.endswith(".py")},
                                 {"resources/library_overview.py"})
                for name in all_notices:
                    with self.subTest(notice=name):
                        expected = git(ROOT, "show", "HEAD:" + name)
                        self.assertEqual(archive.read("skin.aura/" + name), expected)
                        self.assertEqual(one["files"][name]["sha256"], hashlib.sha256(expected).hexdigest())
                self.assertFalse(any(n.startswith(("docs/", "tools/", "private/", "evidence/")) for n in members))

    def test_public_release_and_safety_facts(self):
        readme = (ROOT / "README.md").read_text()
        for phrase in ("2.1.1 ALPHA", "2.2.0~stage14.1", "21.3", "5.17.0",
                       "bf4f74a2a0d4b80670213f0b6fdb8728b33dd5ab",
                       "a5dc17aadfc5f14ed4807a2c16d55e23e3dd5fb5320fb9eb93885d3a0cbddb92",
                       "repository.ai.kodi-0.1.1.zip", "tid=328558", "tid=388999",
                       "Estuary THROUGH", "only THEN switch back", "xbmcbackup.val",
                       "Trending Movies", "Trending TV Shows", "Popular Movies",
                        "Popular TV Shows", "Upcoming Movies"):
            self.assertIn(phrase, readme)
        self.assertNotRegex(readme, r"!\[[^\]]*\]\([^)]*screenshot")
        self.assertRegex(readme, r"\A# [^\n]+\n\n!\[[^\]]+\]\(fanart\.jpg\)")

    def test_manifest_changes_are_only_private_version_and_python_floor(self):
        current = ET.parse(ROOT / "addon.xml").getroot()
        original = ET.fromstring(git(ROOT, "show", "145687548eee42efa8f84c65665f8b4eb4f9412e:addon.xml"))
        self.assertEqual(current.get("version"), VERSION)
        python = current.find("./requires/import[@addon='xbmc.python']")
        self.assertEqual(python.attrib, {"addon": "xbmc.python", "version": "3.0.1"})
        current.find("requires").remove(python)
        current.set("version", original.get("version"))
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
