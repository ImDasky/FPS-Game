"""Original procedural PBR textures for the fictional E-PWALL-001 art study.
No photo scans, external textures, physical damage parameters or third-party sources.
"""
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent / "textures"
OUT.mkdir(exist_ok=True)
N = 1024
v, u = np.mgrid[0:N, 0:N].astype(np.float32) / N
rng = np.random.default_rng(1917)

def noise(f, octaves=12):
    result = np.zeros_like(u)
    for i in range(octaves):
        a, b = (int(x) for x in rng.integers(-f, f + 1, size=2))
        if a == 0 and b == 0:
            a = 1
        result += np.sin(2 * np.pi * (a * u + b * v) + rng.uniform(-np.pi, np.pi))
    return result / np.sqrt(octaves / 2)

def image(name, arr):
    arr = np.clip(np.round(arr * 255), 0, 255).astype("uint8")
    Image.fromarray(arr).save(OUT / (name + ".png"), compress_level=6)

def normal(name, height, amplitude):
    # Normal map is optical microdetail only; shell edge and fracture are meshed.
    du = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * amplitude
    dv = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * amplitude
    slope = np.stack((-du, dv, np.ones_like(du)), axis=2)
    slope /= np.linalg.norm(slope, axis=2, keepdims=True)
    image(name, slope * .5 + .5)

cloud = noise(4)
striations = noise(11) * .7 + np.sin((v * 34 + cloud * .25) * (2 * np.pi)) * .30
granule = noise(114, 32) * .6 + noise(206, 34) * .4
pores = np.clip((noise(142, 28) - 1.0) / 2.1, 0, 1) ** 1.6
mineral = np.clip((noise(42, 24) - 1.05) / 2.0, 0, 1)
oxide = np.clip(cloud * .40 + noise(14) * .21 - .295, 0, .8)
body_pigment = cloud * .022 + striations * .013 + granule * .016 - pores * .120 + mineral * .088
for name, base in (
        ("clay_red", (.47, .291, .249)), ("clay_umber", (.425, .269, .230)),
        ("clay_buff", (.498, .320, .270)), ("clay_scorch", (.379, .265, .237))):
    color = np.asarray(base) + body_pigment[:, :, None] * (1., .95, .86) - oxide[:, :, None] * (.014, .032, .044)
    image(name + "_base", color)
image("clay_rough", .79 + .035 * striations + .055 * pores - .034 * mineral + .025 * cloud)
normal("clay_normal", granule * .33 - pores * .55 + striations * .10, .82)

cut_cluster = noise(32, 29)
cut_pores = np.clip((noise(168, 31) - .55) * .45, 0, 1) ** 1.7
cut_grit = granule * .29 + noise(75, 36) * .21
cut_variation = cut_cluster * .022 + cut_grit * .044 - cut_pores * .12 + mineral * .13
image("fracture_base", np.array((.64, .418, .340)) + cut_variation[:, :, None] * (.99, .82, .69))
image("fracture_rough", .88 + .015 * cloud + .045 * cut_pores - .037 * mineral)
normal("fracture_normal", cut_grit * .43 - .9 * cut_pores + .18 * cut_cluster, .95)

bed_cloud = noise(11)
aggregate = np.clip((noise(95, 28) - .33) * .47, 0, 1) ** 2
bed_pores = np.clip((noise(181, 34) - .75) * .51, 0, 1) ** 2
bed_variation = bed_cloud * .017 + granule * .019 + aggregate * .105 - bed_pores * .112
image("mortar_base", np.array((.306, .289, .256)) + bed_variation[:, :, None] * (1., .94, .85))
image("mortar_rough", .855 + .035 * bed_cloud - .025 * aggregate + .04 * bed_pores)
normal("mortar_normal", granule * .22 - bed_pores * .55 + aggregate * .27, .78)

floor_variation = .012 * cloud + .012 * granule + .011 * noise(18) - .06 * bed_pores + .026 * aggregate
image("floor_base", np.array((.254, .240, .222)) + floor_variation[:, :, None])
image("floor_rough", .79 + .048 * bed_cloud + .028 * granule)
normal("floor_normal", granule * .21 - bed_pores * .35 + aggregate * .16, .66)
