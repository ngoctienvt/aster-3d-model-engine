# Sky creatures: continuous skin

- Where: `acs_sky.py` and `acs_pack.gd` used segmented shells and flat color. Prior Giao Long near check: 5,072 triangles. Needed: continuous spine, three-joint wing blend, painted materials.
- Change: use the skinned sky workflow in `docs/creatures.md`; existing S58 generators remain unchanged. Reproduce locally with `python _tmp/verify60.py forge pack show` in this lane only. Use a fresh output directory for a new review.
- After: Giao Long 13,852/3,488, Hung Phượng control 13,436/3,680. Both LODs of five models checked in Godot 4.8, seven sample times per clip. Geometry checks compare pre-Blender loft with Blender output, not visual similarity to concept art. Reports: `_tmp/sky60/*_lod_*/check.json`, `_tmp/sky60/pack.log`, `_tmp/show60/report.json`.
- Limits: small silhouettes at 32 tiles, heavy embedded maps, procedural cavity shading, overlapping bosses in the shared showcase. Use the separate 32-tile views in the sheet for scale. No game runtime profiling.
