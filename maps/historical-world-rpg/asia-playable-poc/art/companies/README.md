# Standard company artwork

Original designs for the 3 town-recruited unit classes. Town Guards have a blue
coat and woven round shield; Harbor Bowmen have a broad reed hat and visible
quiver; Road Lancers wear a restrained red sash and ride a compact pony. The
visuals distinguish normal recruits from the existing 6 sponsor formations and
fit the expansion's coastal setting without copying the original map assets.
These are game interpretations, not historical uniform reproductions.

```sh
blender -b -t 4 -P art/companies/make_garrison_companies.py -- /tmp/harbor-garrison --preview
blender -b -t 4 -P art/companies/verify_blender_motion.py -- /tmp/harbor-garrison
python3 art/companies/pack_garrison.py prior/manifest.json /tmp/harbor-garrison new-bundle
```

The prior bundle is the pinned full commissioned-fleet bundle with company
roles 4–9. Packing verifies new model chunks and sequences, attachments, texture
paths, and exact decoded swatches; the original company type is still the unit
spawn type. The Blender motion verifier samples all 5 animated sequences from
each editable model. Neither preview nor verification is a native Warcraft run.
