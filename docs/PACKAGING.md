# Historical private Stage 14 packaging

For the current 2.2.1 artwork candidate, see [its build notes](ORIGINAL-BRANDING-221.md). The Stage 14 version and filename references below describe 2.2.0 history.

**2.2.0 BETA version freeze; forthcoming, private build only. PUBLIC DISTRIBUTION
BLOCKERS remain unresolved.** The owner must separately approve the exact manifest,
distribution of the Python adapter, rights, unofficial admission and publication. Determinism is not
permission, runtime acceptance or official Kodi repository approval. See the
[license review](THIRD-PARTY-LICENSE-REVIEW.md) and [user guide](../README.md).

## Identity and dependencies

Current source and tooling must agree on `skin.aura`, `Aura`, provider
`kcook98765`, and **`2.2.0`** (displayed as **2.2.0 BETA** in release documentation).
**`2.1.90` remains the already qualified historical private version**; its
qualification does not transfer to this freeze. Numeric ordering remains
**2.1.1 < 2.1.90 < 2.2.0**. Tests use strict numeric split/tuple
comparison only for these three versions, not a general Kodi version comparator.
Official Omega add-on checker **0.0.36** rejects the former tilde-suffixed
candidate with `InvalidVersion` before scanning: its Python/PEP 440 version
parser does not accept that spelling, although Kodi natively installs it.
Native installability therefore does not establish checker compatibility;
numeric identity alone does not establish a successful checker scan.
The **2.2.0 BETA** release is forthcoming; its build remains private pending the
owner approvals above. The public **2.1.1 ALPHA** artifact,
source pin, URL and checksum in README.md remain frozen.

The proposed manifest adds a direct **`xbmc.python` 3.0.1** requirement because
Aura now owns `resources/library_overview.py`, invoked by
`RunScript(special://skin/resources/library_overview.py)`. Relying on helpers'
transitive Python requirements would hide Aura's own runtime requirement. This
is the Omega Python **API** floor (the pinned core provider is 3.0.1), not a
Python 3.0.1 interpreter requirement or multi-platform qualification. RunScript
accepts a Python path without a script extension; no service/plugin extension
or extra entry point is needed. GUI remains **5.17.0**. All third-party helper
IDs, floors and required resource packs are preserved. Kodi's official Omega
repository resolves their dependency graph. The script's policy/distribution
finding remains a separate owner gate even with this declaration.

The adapter is a one-shot read-only snapshot: 18 bounded local JSON-RPC requests,
window properties, no provider/network client, polling, persistent cache or
library mutation. Native maintenance XML uses standard Kodi update/settings
routes and confirmations; the adapter does not scan/clean. Its exact code and
the campaign routes are unchanged by this preparation.

## Reviewed membership and digest repair

The review anchor remains `2402785e7f5e16184955a5bc1f1e92ef666fb7da`.
Do not move it to HEAD or regenerate approval during a build. Independent Git
tree comparison establishes these facts:

- Anchor inventory under the historical predicate: **1,801** files.
- Earlier notice-only approval: **1,802**, adding root
  `THIRD-PARTY-NOTICES.txt`; its pin was
  `200b1d2aa5d11e83afa0cc725d3feb112900d74a4681a805304044ef8e831979`.
- Inherited exact manifest: **1,806**, digest
  `0df24ff354c073cdf7a286d0d67f5467c54f6938ddc237d28aa12c28c6612812`.
  Its only further additions were the **four notices** below, not eight files.
- Before the approved font delta, the source tree had **eight added runtime paths since the anchor**:
  those four notices and four campaign paths. The root notice is accounted for
  separately. No notice is removed or rewritten here.

| Four inherited notices retained | Four campaign paths newly listed |
| --- | --- |
| `fonts/Apache-2.0.txt` | `1080i/Custom_1141_SearchCategories.xml` |
| `fonts/Roboto-Regular-LineSpacingMod-NOTICE.txt` | `1080i/Custom_1142_LibraryOverview.xml` |
| `resources/ICONMONSTR-LICENSE.txt` | `1080i/Custom_1143_LibraryMaintenance.xml` |
| `resources/LEGACY-ASSET-NOTICES.txt` | `resources/library_overview.py` |

Stage 14 also replaces current root `README` with **`README.md`**. The pre-font
manifest contained **1,810 files**, SHA-256
`b82f0287f7769d405d684039d23899bafb514a7e33e0d56a9353ea8c4a467546`.

The approved 2.2.0 BETA delta adds `fonts/lyrics/DejaVuSans-Bold.ttf`,
`fonts/lyrics/DejaVuSansCondensed.ttf` and their shared `fonts/lyrics/DejaVu-LICENSE.txt`.
It removes `fonts/lyrics/SF Distant Galaxy.ttf` and `fonts/lyrics/nasalization-rg.ttf`.
The retired fonts' notices and the four reviewed notices above remain verbatim.
See the [license review](THIRD-PARTY-LICENSE-REVIEW.md) for provenance and checksums.
That candidate changed `1080i/Font.xml` and the root third-party notice.
The intermediate manifest contained **1,811 files**, SHA-256
`e61a770afa3d384606d53b546a18aff9a4d26944360a53605e90c31e6c964df7`.

The material clearance delta removes 504 reviewed paths listed in
`tools/runtime-material-exclusions.txt`. The existing licensed fonts fill the
removed lyrics slots. Audio and subtitle language codes replace the flag PNGs.
The view settings keep their toggles, the album fallback files use the existing
Aura geometry and inherited screenshots are omitted. The manifest contains
**1,307 files** before icon clearance, SHA-256 `1ed3e4e3d4b95dfef6782f7a7cc6e605d525a3ce7f1d330ace5f379e3707e10d`.

Icon clearance changes 240 existing PNGs in place and adds two upstream
license and attribution files. The pinned manifest contains **1,309 files**
with SHA-256 `4284a77a439d3d9170cc48c64ae3f60a3f17cdad38e6967713def6d3616a9312`. Kodi loads the shipped PNGs directly.

`RUNTIME_REVIEW_ADDITIONS` and `RUNTIME_REVIEW_REMOVALS` record the exact delta;
receipts retain both. `runtime_path` admits **only** the exact Python path above
and the root README.md exception. No general `.py` or Markdown acceptance is
introduced. Exact sorted UTF-8/LF membership and the fixed digest remain
mandatory. Unlisted files (including ignored/untracked files), missing files,
links, devices, private data and generated content fail closed before output.
The disk scan and safe component-by-component reads remain in place.

## Local build and tests

Use Python 3.10+ and Git from this exact repository root. Keep baseline history
at `203aba5117f185a34fef773134d3cf955cbf2c7a`; exports/shallow clones missing
that history are insufficient. Use a **new** output directory under an existing
native Linux `/tmp` parent, outside source, without symlink ancestors:

```sh
python3 -B tools/build_omega.py --output /tmp/aura-stage14-private
python3 -B -m unittest discover -s tools -p 'test_*.py' -v
```

The output contains `skin.aura/`,
`skin.aura-2.2.0-omega-stage14-private.zip` and private `receipt.json`.
The builder snapshots bytes before output and writes a **file-only ZIP** in
lexicographic member order under `skin.aura/`, with no explicit directory entries.
Every member has Unix regular-file mode **0100644**, timestamp
**1980-01-01 00:00:00**, and DEFLATE level **9** compression. The staging tree
still contains directories normalized to **0755**, including those recorded in
the receipt; staged files remain **0644**. The builder verifies the exact ZIP
inventory/order, Unix type/mode, timestamp/compression, CRC and source/stage/ZIP
content readback, plus staging directory modes and file inventory. Receipt
structure and source/file/directory/hash semantics are preserved. The builder
does **not** validate the add-on or authorize deployment.
Retain artifact hashes and receipts privately outside Git. Branding work can
change image bytes concurrently; receipts describe the bytes actually read,
not an automatically frozen/release-qualified tree.

Historical comparison uses a separate new directory:

```sh
python3 -B tools/build_omega.py --baseline --output /tmp/aura-baseline-comparison
```

Historical `payload_path` and `HISTORICAL_ROOT_FILES` retain the old **README**
path and exclude Python. `--baseline` still uses Git archive of the original
commit, **2.0.23**, **1,802 files**, and
`skin.aura-2.0.23-omega-baseline-local.zip`. It omits later notices and campaign
files; it is not relabelled to the current version. Its known checker failures
remain failures. Source archive behavior is unchanged: `.gitattributes` excludes
development docs/tools/policy, not runtime notices. Neither GitHub source ZIPs
nor Git archive are supported installers.

## Remaining gates

- Obtain the separate owner approvals above; retain all font/icon/artwork terms
  and unresolved rights restrictions. A top-level license clears none of them.
- Run the isolated Omega Toolkit lane/checker and retain warnings, cache
  provenance, skipped stages and inherited failures. Packaging tests alone do
  not establish validation or native acceptance; see [Testing](TESTING.md).
- Documentation/notice tests follow the current candidate; historical baseline
  checks retain their original identities. Manifest/dependency comparisons use
  permanent pre-campaign pin `145687548eee42efa8f84c65665f8b4eb4f9412e`, not HEAD.
  Run the full suite above; do not suppress unrelated historical failures.
- Legacy screenshots remain a separate gate; candidate captures stay private
  pending review. Branded fanart is committed at `5f7a96d` and used by README;
  acceptable dimensions alone do not establish authenticity/rights.
- Any native install, upgrade, dependency resolution, adapter execution or
  recovery check needs separately authorized disposable runtime evidence.
  This source-only task uses no native/MCP or production access.

Keep private archives, raw reports, captures, receipts, metadata caches and user
data outside source and packages. Publication, tags, pushes and releases require
separate explicit approval.
