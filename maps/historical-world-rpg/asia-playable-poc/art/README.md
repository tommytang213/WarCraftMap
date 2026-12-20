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
