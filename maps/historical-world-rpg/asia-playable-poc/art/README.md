# Harbor Trials original-art rebuild input

`rebuild-manifest.json` pins the names, bytes, and role bindings of authored
Harbor Trials art. The build-time asset bundle contains only these new
assets; it is separate from the private third-party base map.

Use this directory structure when assembling the inputs:

```text
art-bundle/
  manifest.json    # byte-for-byte copy of rebuild-manifest.json
  assets/
    <declared MDX and BLP files>
```

The builder validates per-file SHA-256, canonical archive paths, references
between models and textures, permitted role bindings, and archive readback.
No incoming or extracted third-party game assets may be added to this
bundle. The current checkpoint is not an art completeness or native-client
acceptance receipt.

`world-gear-manifest.json` is the complete only-real-gear candidate bundle
manifest. It extends the base 100-asset original art bundle with the 12
`satchel_gear_*.blp` outputs of:

```sh
python3 art/inventory/gear_icons.py /tmp/harbor-real-gear
```

Keep the base bundle's original files and copy those 12 BLP files (not the
preview) into its `assets/` directory. Use a copy of the world-gear manifest
next to that directory. It pins byte-for-byte inputs and all original model
bindings. Do not add the 3 technical fixture icons. The separate
`--world-gear` build mode requires all 35 skin bindings and the exact 12
authored gear icons; its output name ends in `.world-gear.w3x`. The technical
fixture remains separate. The original map and all compiled map binaries
stay private.
