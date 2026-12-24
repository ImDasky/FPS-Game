"""Optional single convex interior collision proxy for tools. No gameplay layer is enabled."""
from pathlib import Path
import numpy as np
from form import form
D=Path(__file__).resolve().parents[1];p=D/'production/collision'
# Conservative inset sample points. This low-complexity proxy never claims to fit individual pits.
params=[(.08,.10,.13),(.50,.10,.10),(.92,.12,.14),(.89,.75,.14),(.67,.88,.14),(.35,.90,.14),(.09,.78,.14),(.08,.11,.84),(.54,.11,.87),(.91,.15,.83),(.88,.72,.82),(.64,.85,.85),(.36,.86,.86),(.11,.77,.81)]
v=form(*np.array(params).T)/1000.;obj=next((D/'production/meshes').glob('*Near.obj'));vv=np.array([list(map(float,l.split()[1:])) for l in obj.open() if l.startswith('v ')])
# Avoid recomputing the common OBJ baseline from parameters of the interior hull; derive actual
# datum from a top source point of known u,v,w.
first=form(np.array([0.]),np.array([0.]),np.array([1.]))[0]/1000.;delta=first[1]-vv[0][1];v[:,1]-=delta
out='[gd_resource type="ConvexPolygonShape3D" format=3]\n[resource]\nresource_name="Optional conservative inert chunk proxy"\npoints=PackedVector3Array('+', '.join('%.8f'%i for i in v.ravel())+')\n';(p/'COL_URB_CivicPrecastNosing_002.tres').write_text(out)
