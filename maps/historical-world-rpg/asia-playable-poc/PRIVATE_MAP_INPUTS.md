# Private map inputs for the reviewed world-rebuild checkpoint

This branch is an authored source backup, not a distribution of the original map or its extracted assets/data. The full reviewed source overlay and private output are preserved separately by the owner. To reproduce or run the complete exact-map regression suite, restore the private baseline and these two files from that private source overlay:

- `harbor_layout.py`: exact layout witness/catalog for the original city rectangles and newly authored contacts.
- `scenario/regional_manifest.json`: private geometry-derived region registry.

The registry generation logic and other authored source remain in this branch. Do not commit the original W3X, any extracted files, geometry manifest, or derived gameplay map. Final private candidate passed 861 source tests plus packed-map checks; native Reforged validation was not performed.
