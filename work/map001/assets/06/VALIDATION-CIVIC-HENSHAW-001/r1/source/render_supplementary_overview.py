"""Execute exactly the existing matched CPU source replay with one additional actual registered camera.
Usage: copy the original native array export to a separate working directory without editing its bodies;
add actual-native-supplementary-overview-camera.json camera to a copy of its manifest there.
blender -b -t 2 -P thisfile -- HOST SUPPLEMENTARY_ARRAY_EXPORT OUTPUT"""
from pathlib import Path
source=Path(__file__).resolve().with_name('render_actual_civic_group.py')
raw=source.read_text()
old="for name in ['ActualGroupApproachEye','ActualGroupSideEye']:"
assert raw.count(old)==1
raw=raw.replace(old,"for name in ['ActualGroupOverviewEye']:")
raw=raw.replace("actual-assembled-source-render-receipt.json","actual-supplementary-source-render-receipt.json")
exec(compile(raw,str(source),'exec'),{'__file__':str(source),'__name__':'__main__'})
