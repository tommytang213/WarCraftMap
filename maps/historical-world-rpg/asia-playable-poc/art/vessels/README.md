# Commissioned hull artwork

These are stylized, hand-authored game designs for the existing coastal packet,
harbor escort and ocean merchant junk, not exact replicas of historic vessels.
The packet has one low sail and an open working deck with a wicker canopy. The
escort has a lean blue-rimmed hull and raised lookout decks. The deep merchant
junk carries 3 rigs around wide hatches and a red stern house. Gameplay remains
the original Harbor Trials hull entry; no change to price, equipment, pathing,
ownership, capacity, endurance, or combat. Original map ships are unaffected.

Rebuild the imported MDX and BLP using a new output directory:

```sh
blender -b -t 4 -P art/vessels/make_coastal_hulls.py -- /tmp/harbor-coastal --preview
for hull in coastal_packet harbor_escort ocean_merchant_junk; do
  python3 art/vessels/classic_model.py "/tmp/harbor-coastal/$hull.json" "/tmp/harbor-coastal/$hull.mdx"
  python3 art/vessels/classic_model.py "/tmp/harbor-coastal/$hull.ppm" "/tmp/harbor-coastal/$hull.blp"
done
python3 art/vessels/verify_coastal.py /tmp/harbor-coastal
```

Omit `--preview` to skip non-game Blender scenes and CPU renders. Then run `python3 art/vessels/extend_bundle.py prior/manifest.json /tmp/harbor-coastal new-bundle` against the previous verified bundle. The
verifier reopens all classic MDX and BLP files, validates exact texture paths,
geoset structure and bone/attachment IDs, and compares byte-for-byte rebuilds.
The preview is a visual check, not a native Warcraft capture. The preserved
private art bundle supplies the unchanged artwork not generated here.
