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
- Geomancy's unmodified/no-renaming condition, BOXING's limited-use conditions
  and The Bold Font's unclear redistribution grant remain disclosed.
- iconmonstr permits application-design use but has redistribution restrictions;
  applicable source/downstream permission and asset mapping remain unresolved.
- Language flags contain a separate non-profitable/opensource condition. Some
  inherited photographs, previews and other artwork lack established provenance.
  Trademark rights are separate from copyright and project licensing.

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

This is a personal continuation for Kodi 21.3, not a comprehensive historical
rights-reconstruction project. Only the two font binaries are replaced as
approved above; no other fonts, icons, flags, artwork or original notices change.
No further broad asset investigations are scheduled under the current scope.

These boundaries do not erase restrictions or certify compliance. Public source
and ZIP distribution still require applicable permission. Any specific asset
change or rights-resolution work needs a separate decision. Deleting a file at
a future branch tip would not remove it from retained Git history.

See [Publication](PUBLICATION.md) for the separation between development-source
publication and installable-release requirements. No source push or release
is authorized by these documents.
