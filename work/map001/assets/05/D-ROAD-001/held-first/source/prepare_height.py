from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter
import numpy as np
root=Path(__file__).resolve().parents[1]
raw=np.asarray(Image.open(root/'maps/Asphalt033_2K-PNG_Displacement.png')).astype(np.float32)/65535
filtered=gaussian_filter(raw,18,mode='wrap')
np.save(root/'source'/'height-filtered.npy',filtered)
np.save(root/'source'/'height-original.npy',raw)
