# Cultivation Together - model showcase

Run from the engine root in PowerShell. Use Python with Pillow and the Godot 4.8 console executable. Set `$plan` to the production plan directory, `$reference` to the comparison image and `$delivery` to the folder containing the delivered GLBs, textures and `characters/`. Use only trusted deliveries: Godot scenes can include scripts.

```powershell
python godot/tools/cultivation-showcase.py --godot $env:GODOT_48 --plan $plan --root $delivery --reference $reference --only ct_well,ct_stove,ct_store,disciple_herbalist --out _tmp/showcase-test
```

Use a new output folder for each run. The launcher copies the delivery to an isolated Godot project and invokes `build-slot.py`. CSV groups are sorted, then placed three cells apart along both X and Z. Use small batches for the 12-cell view; large models or batches may exceed the frame. Directory deliveries use `--lod near` (default) or `--lod far`. Use self-contained GLB or packed model scenes; no editor import pass runs.

`32-045.png` is the default gameplay view. Names encode width in cells and yaw in degrees. `-cut` hides nodes named roof, `-25` scales to 480 by 270, and `-gray` removes colour. `reference.png` pairs the 12-cell view with the supplied image. Compare PNGs and `report.json` across two runs, not debug logs. The report counts visible triangle-list surfaces, unique active materials and mesh bounds at load, not animated bounds. Frame values are visible viewport draw calls including the ground, not per-model estimates. Check `debug.log` for loader diagnostics; missing models fail the command. This does not replace mesh QA.
