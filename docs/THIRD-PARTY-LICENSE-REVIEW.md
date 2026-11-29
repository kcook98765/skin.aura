# Third-party licensing: bounded continuation policy

The shipped [THIRD-PARTY-NOTICES.txt](../THIRD-PARTY-NOTICES.txt) is the concise
attribution and known-limitations summary. Existing full license files,
copyright notices and retained font metadata remain unchanged. The summary supplements
them; it neither replaces their terms nor grants permission.

## Known position

- Aura's project license remains CC BY-NC-SA 4.0; third-party assets retain
  their own terms and are not automatically relicensed under that notice.
- The supplied Apache/OFL font notices must continue to reach recipients.
  Roboto LineSpacingMod's modifier/source is documented in the shipped notice;
  exact-build and modification-notice questions are not declared fully resolved.
- SF Distant Galaxy and Nasalization binaries are removed from current source
  and the current runtime ZIP, replaced by unmodified DejaVu Sans Bold and
  DejaVu Sans Condensed Book 2.37 under Bitstream Vera and Arev terms. Their historical notices remain verbatim;
  they document retired assets, not current dependencies or replacement terms.
  Product-bundling/public-sharing restrictions remain relevant to retained Git
  history and old archives; removal supplies no retroactive permission.
- The Geomancy, BOXING and The Bold Font binaries are absent from the current
  candidate. Their supplied notices remain. Existing DejaVu faces fill their
  lyrics slots and preserve printable glyph coverage.
- Aura displays Kodi language codes in its audio and subtitle rows. The Knavs
  PNGs are absent from the candidate. Their original notice remains.
- The ten album fallbacks use the geometric compositions from source commit
  `2a08ad2`. Eleven commercial-art view previews, two unused photos and five
  inherited screenshots are omitted.
- The 225 old picker PNG paths and 15 reproduced pictograms now contain cleared
  generic Material Design Icons 7.4.47 under Apache 2.0. The legacy iconmonstr
  notices remain in the package for historical attribution. The pinned
  [mapping and attribution notice](../resources/MATERIAL-DESIGN-ICONS-NOTICE.txt)
  identifies every raster conversion, including generic stand-ins for logos.
- Current Aura splash and icon carry the original wordmark, the Matrix changes
  by Muhammad Hussein Ammari (xmha97), and the Omega edit. The original Aura
  project grant covers licensor-controlled content. The inherited blue Matrix
  background and any third-party layers lack independent rights verification.

## Approved 2.2.0 BETA font delta and provenance

The two TrueType faces and their shared license were extracted unchanged from
`dejavu-fonts-ttf-2.37.tar.bz2` in the [official DejaVu 2.37 release](https://github.com/dejavu-fonts/dejavu-fonts/releases/tag/version_2_37)
(source `0eda8a319c08835009849583cd090bb5b141ce25`). The archive SHA-256
is `fa9ca4d13871dd122f61258a80d01751d603b4d3ee14095d65453b4e846e17d7`.

| Upstream path | Shipped filename under `fonts/lyrics/` | SHA-256 |
| --- | --- | --- |
| `ttf/DejaVuSans-Bold.ttf` | `DejaVuSans-Bold.ttf` | `e6476c1b80502924294eed40894c5b18e06c181444ca953e5334262df9c27724` |
| `ttf/DejaVuSansCondensed.ttf` | `DejaVuSansCondensed.ttf` | `8550cd5ca1acb65a8fc7877c46939cd0b4d909f8e7bc1e24716873d918c5e549` |
| `LICENSE` | `DejaVu-LICENSE.txt` | `7a083b136e64d064794c3419751e5c7dd10d2f64c108fe5ba161eae5e5958a93` |

The Bitstream Vera and Arev license terms permit redistribution in a software
bundle with the required notices. The project attributes the fonts to
Bitstream, Inc., Arev glyphs to Tavmjong Bah, and places its own DejaVu changes
in the public domain. The unmodified font files retain their upstream names and
license terms. See the [upstream license](https://dejavu-fonts.github.io/License.html).

Both Aura fontsets retain the existing lyrics font identifiers and spacing.
DejaVu Sans Bold uses uppercase styling to match the old capital-shaped
glyphs. The large display slots use size 108, with size 96 in the two layouts
where main and secondary lyrics share vertical space. The Condensed Book face keeps
the existing bold styling for the Nasalization slots. Both replacements cover
all printable code points supported by the respective old face.

`SF Distant Galaxy_Readme.txt` and `nasalization_license.pdf` remain historical
notices. The four previously reviewed Apache, Roboto, iconmonstr and legacy
asset notices and all other supplied notices remain byte-identical.

## Current scope

The minimal material clearance retains both current Omega branding files.
The owner accepts the outstanding provenance findings. The distribution
repository's exact Alpha exceptions cover their original artifacts. The
retained Beta branding still needs affirmative rights evidence or a separately
reviewed artifact-specific repository admission policy. Repository admission
does not grant underlying third-party rights.

See [Publication](PUBLICATION.md) for the source and installable-release
workflow. Remaining evidence and deferred material work are tracked in
[Aura issue #59](https://github.com/kcook98765/skin.aura/issues/59).
