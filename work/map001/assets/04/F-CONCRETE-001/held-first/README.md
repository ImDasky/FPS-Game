# F-CONCRETE-001 · Weathered cast-concrete chunk

**Detached review candidate.** A single original fictional concrete chunk from a modern industrial art kit. Retained cast skin runs into an irregular solid exposed interior. The rough edge, chipped shape, real inclusions and contact are recognizable without shader detail. Original authoring only: no scan, third-party asset, imitation of a branded game asset, or model of real-world destructive behavior.

The chunk sits at the object-space floor origin. Its binder is about 0.408 × 0.195 × 0.257 m in native Godot X/Y/Z. The negative control keeps the same broad body but deliberately removes local geometric detail and embedded clasts. It is never exported. In the actual detailed source, 232 differently sized clasts partly cross their exact supporting binder triangles. Thirty-five low-LOD clasts are re-seated onto the corresponding reduced binder, rather than reusing potentially floating positions.

## Editable and native assets

- `source/F-CONCRETE-001.blend` is a packed, editable Blender scene. The source script uses a constrained irregular cap, a solid side wall and base, a continuous authored UV field and genuine embedded mineral geometry. `source/textures/` includes original 1024-square base/roughness/tangent-normal textures. All five materials are dielectric.
- `prefab/art/f_concrete_001.glb` is portable standard uncompressed glTF with its materials and corresponding near/reduced geometry. Native detail = 9,036 triangles; reduced = 1,504 (about 83% fewer). Exact no-float/shape evidence is in `proof/editable_receipt.json`. This is not runtime LOD distance/performance proof.
- `prefab/f_concrete_001.tscn` is an isolated Godot 4.8 art prefab. Default collision is **off**. Optional demonstration probe is a small central box on a reserved private layer, checked inside the binder by nine saved-mesh vertical samples; it is not full convex hull gameplay collision. No physics launch, weapon, live placement, automation, or multiplayer system is shipped.
- Open `prefab/project.godot` for the detached GL Compatibility review: **L** compares mesh detail, **Tab** switches side, **P** toggles the isolated art probe. The Godot check uses standard synthetic events and native ray/mesh/visibility results. It does not establish Godot rendered pixels or real hardware performance.

## Actual evidence

The neutral-material, reverse, gray proof, intentional smoother control, true topology overlay and 20 cm scale ruler have actual Blender Cycles render receipts. The gray comparison uses the same camera/light and all gray, rough material with no base/roughness/normal texture input. The wireframe is generated from the saved mesh, not illustrated. The ruler is separate presentation geometry and not exported. `proof/render_receipts.json` identifies completed source-matched images; artifact claims apply only to listed renders. Published PNG copies remove only path metadata and keep decoded pixels identical.

```sh
python3 source/make_materials.py
blender -b -t 2 --python-exit-code 6 -P source/build_chunk.py
blender -b source/F-CONCRETE-001.blend -t 1 --python-exit-code 6 -P source/reopen_proof.py
godot --headless --path prefab --editor --import --quit
godot --headless --path prefab --fixed-fps 60 --script res://scripts/prove_chunk.gd -- "$PWD/proof/engine_receipt.json"
blender -b source/F-CONCRETE-001.blend -t 2 --python-exit-code 6 -P source/render_proof.py
python3 source/check_proof.py --full --output proof/technical_receipt.json
```

Python proof uses NumPy and Pillow. Blender evidence is offline Cycles CPU at 960×720, up to 64 samples with adaptive minimum 28. No denoiser is used. The visual result, live placement/collision policy, target GPU and any depth/LOD transition in a composed map still require independent review. The work did not modify the game or a repository branch. No numerical visual score or AAA parity is claimed.
