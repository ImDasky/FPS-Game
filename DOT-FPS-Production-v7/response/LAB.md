# Rebuild the 03.2 studies

The saved scene is response/lab/plates/Response-Lab.blend. Select Fired clay or Coated steel in the scene menu. Set frames 1 through 4 for stock, service, absorbed moisture and film. Use the rendered camera view or F12. The scene contains two meshes and 18 packed shader inputs. Selecting a frame changes the material only. The geometry does not animate. All scenes save with the left key. The renderer moves that light for the second series.

## Inspect without rebuilding

Run from the extracted package root.

```sh
python -m pip install -r requirements.txt
python response/view.py
python response/validate_view.py Response-Lab-032.html
python response/lab/check.py
python response/lab/probes.py
python dot.py brick --inspect brick.r_water
python dot.py --inspect metal.r_lobe
python verify.py
```

The HTML viewer contains the sixteen original Cycles renders. Its controls use CSS. Open the file in a local browser that allows embedded PNGs. It has no network dependencies. A static contact sheet can be regenerated with ImageMagick 7, Bash and the DejaVu fonts on Linux. From response/lab run `bash board.sh Response-Study-032.png`.

## Signal generation

Work in a copy of the extraction. Both signal sources reuse prior geometry. The steel surface comes from studies/swatches/metal/form.npy. The brick reads examples/master.f32 and the matching cell records. The file response/lab/grain.npz holds only the prior joint and signed microheight fields. No previous lit RGB is reused.

```sh
python response/lab/manufacture.py scratch-inputs --witness
```

The output directory must be new. This command also saves large signal.npz files in the two family folders. Leave off --witness to emit just the renderer inputs and reports. Reopening the 8-bit wet interchange checks the actual bytes against the floating-point source. The study's quantization budgets are 0.0045 for linear RGB, 0.002 for scalar fields and 0.42° for signed normals. They cover this interchange experiment only. Do not copy those limits into a release contract. Every generated signal is synthetic, even when it meets a technical tolerance.

To rebuild grain.npz from the original numerical signals, run the following in a separate copy of the project. It checks the height file digest before extracting the two fields.

```sh
python brick/skin.py brick/relief
python response/lab/extract.py brick/relief
```

The render script reads response/lab/inputs. To try modified signals, generate a fresh pair of input directories and substitute them in a separate working copy. The stock file drives the palette and main response controls. The formulas for deposits, uptake and the thin surface film are separate operations in manufacture.py. The handoff stores the following signals.

| Signal | Meaning |
|---|---|
| form.npy | Fixed 03.1 signed visible depth in mm |
| color0, color1, color2 | Stock, service and damp base in sRGB. Film uses the same color2 |
| normal0, normal1 | +Y fine tangent normal for stock and service. Damp and film retain normal1 |
| pack0, pack1, pack3 | Linear film weight, perceptual roughness and metallic. Damp shares pack1 |
| coatNormal | Independent thin-interface normal, evaluated when the film is active |
| events | Diagnostic deposit, absorbed moisture and film fields |
| regions | Brick uses visible clay, lime and deposits. Sheet uses paint, primer and exposed conductor |
| oxide | Visible oxidized region on the sheet. The remaining component is deposit |
| report.json | Coverage, field statistics, digests and worst reopened interchange errors |

## Cycles regeneration

The script uses the plates folder only for output. To keep the provided files untouched, direct the build into a fresh folder. Use Blender 4.3.2 or verify the node socket names and linked color transforms on your version. CPU rendering takes several minutes.

```sh
blender -b --factory-startup -t 8 --python-exit-code 1 -P response/lab/render.py -- 1056 56 rerender save brick.1234.LR metal.1234.LR
```

The renderer saves and reloads the project before the two scene passes. Each state must activate the expected five mix factors. For an existing output folder with this saved blend, use reopen in place of save. The saved project's resolution and sample settings then govern. A requested list such as metal.34.R restricts the output. Review controls rely on the contents of response/lab/plates, so copy validated regenerations there only in the working copy.

## Where the proof stops

The viewer and the two Blender scenes are independent study evidence. The numerical highlight fit is a separate analytical control. The mip comparison tests normal and roughness filtering on two stock patches under a single direct specular model. The open reference catalog, game build, real GPU timings and human decisions remain independent requirements. Nothing in this package creates a production approval, executes an external model or imports anything into a user's project.
