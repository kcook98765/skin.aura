# Aura 2.2.1 artwork candidate

The new artwork is an original plum twilight gradient, geometric light
ribbons and a hand-drawn AURA wordmark. It uses no copy, tracing, input image,
font or artwork from the old branding. [The renderer](../tools/render_original_branding.py)
is the editable source. Output: opaque RGB icon at 512 × 512 and JPEG fanart at
1920 × 1080. Existing Aura credits and third-party notices are retained.

Run the renderer from the source checkout with Pillow, then build a private
candidate with Python 3.10 or newer and Git history available:

```sh
python3 -B tools/render_original_branding.py
python3 -B tools/build_omega.py --output /tmp/aura-221-original-branding
python3 -B -m unittest discover -s tools -p 'test_*.py' -v
```

The builder emits a deterministic installable ZIP and a package receipt. Source
archives are not installable ZIPs. No layout, script, focus behavior, settings,
or dependency floor changed. This candidate requires independent material and
runtime review before any public release. It does not extend or renew approval
for the existing 2.2.0 binary.
