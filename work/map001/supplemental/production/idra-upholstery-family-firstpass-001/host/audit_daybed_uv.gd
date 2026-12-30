extends SceneTree
func _initialize():
 var m=load("res://Map001/Props/C-SOFA-003/meshes/SM_BrookfieldAsymmetricDaybed_wood_Near.obj")
 var a=m.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var out=[]
 for k in range(0,ix.size(),3):
  var p=ix[k];var q=ix[k+1];var r=ix[k+2]
  if absf((uv[q]-uv[p]).cross(uv[r]-uv[p]))<1e-12:
   out.append({"p":[[v[p].x,v[p].y,v[p].z],[v[q].x,v[q].y,v[q].z],[v[r].x,v[r].y,v[r].z]],"uv":[[uv[p].x,uv[p].y],[uv[q].x,uv[q].y],[uv[r].x,uv[r].y]]})
 var f=FileAccess.open("res://daybed-native-uv-failed-audit.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));f.close()
 quit()
