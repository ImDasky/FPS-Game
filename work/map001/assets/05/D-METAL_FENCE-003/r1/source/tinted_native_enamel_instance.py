"""Reproduce original actual shader-evaluated enamel photographic-independent companion CPU material instance. Shape derivative/roughness remain actual canonical compiled profile; only intended muted binder color varies."""
import numpy as np
from PIL import Image
from pathlib import Path
import sys
r=Path(sys.argv[-1]);raw=np.load(r/'film-evaluated.npy');rough=raw[:,:,3];binder=np.asarray([.2,.255,.22]);lin=np.where(binder<=.04045,binder/12.92,((binder+.055)/1.055)**2.4);rgb=lin[None,None,:]*(1+.12*(.38-rough[:,:,None]));image=np.where(rgb<=.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055);Image.fromarray(np.uint8(np.rint(np.clip(image,0,1)*255))).save(r/'LarkspurRail-authored-binder.png')
