"""Exact original 16-bit supplier height -> bounded editable source sampling grid.
No new donor or synthesized noise. Source PNG stays in existing licensed library."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from PIL import Image
p=Path(sys.argv[1]);out=Path(sys.argv[2])
expected="18f7556d90ea400c180547d74caddfaf8dc6d3fd7ece9061b5544058e2a5f200"
assert hashlib.sha256(p.read_bytes()).hexdigest()==expected
src=np.asarray(Image.open(p))
assert src.dtype==np.uint16 and src.shape==(2048,2048)
grid=np.rint(src.astype(np.float64).reshape(128,16,128,16).mean(axis=(1,3))).astype(np.uint16)
out.write_text(json.dumps({
 "source":"existing exact Poly Haven Worn Rock Natural 01 CC0 original 2K displacement, K-STONE-001",
 "canonical_original":"work/map001/assets/03/K-STONE-001/donor/originals/worn_rock_natural_01_disp_2k.png",
 "original_sha256":expected,"original_dimensions":[2048,2048],
 "method":"128×128 row-major exact 16×16 unsigned16 source block means, nearest integer; no noise/remap synthesized",
 "source_scale_note":"actual existing runtime stone material metric tile scale, derivative sampled in object-local approximate triplanar registration. Native GPU alignment not established.",
 "grid_dimensions":[128,128],"source_min_max":[int(src.min()),int(src.max())],
 "grid_min_max":[int(grid.min()),int(grid.max())],"raw_grid_sha256":hashlib.sha256(grid.astype("<u2").tobytes()).hexdigest(),
 "grid_uint16":grid.flatten().astype(int).tolist()},separators=(",",":"))+"\n")
