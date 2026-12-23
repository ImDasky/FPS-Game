#!/usr/bin/env bash
set -euo pipefail
test "$#" -eq 3
case "$2" in ""|*/*|..) exit 2;; esac
D0="$(cd "$(dirname "$0")" && pwd)"
A="$D0/$1"; B="$D0/$2"; M="$B/map001/architecture/A-WALL-001"
mkdir -m700 "$B"; mkdir -p "$M" "$B"/{cache,config,data}
cp "$A"/A-WALL-001-{Near,Far}.glb "$M"
cp "$A/A-WALL-001-authored-close.json" "$D0/native.gd" "$D0/make_prefab.gd" "$B"
cat > "$B/project.godot" <<'EOF'
config_version=5
[application]
config/name="MAP001 A-WALL-001 exact isolated prefab verification"
[rendering]
renderer/rendering_method="gl_compatibility"
[physics]
common/physics_ticks_per_second=60
EOF
for piece in Near Far; do
 A0="A-WALL-001-$piece.glb"
 cat > "$M/$A0.import" <<EOF
[remap]
importer="scene"
importer_version=1
type="PackedScene"
[deps]
source_file="res://map001/architecture/A-WALL-001/$A0"
[params]
nodes/root_type=""
nodes/root_name=""
nodes/apply_root_scale=true
nodes/root_scale=1.0
meshes/ensure_tangents=true
meshes/generate_lods=false
meshes/create_shadow_meshes=false
meshes/light_baking=0
meshes/force_disable_compression=true
gltf/naming_version=1
EOF
done
export XDG_CACHE_HOME="$B/cache" XDG_CONFIG_HOME="$B/config" XDG_DATA_HOME="$B/data" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
timeout 200 taskset -c 2,3 godot --headless --path "$B" --editor --import > "$B/import.log" 2>&1
if test "$3" = build; then
 timeout 160 taskset -c 2,3 godot --headless --path "$B" --script make_prefab.gd > "$B/build-prefab.log" 2>&1
else
 cp "$D0/$3/map001/architecture/A-WALL-001/A-WALL-001.tscn" "$M/A-WALL-001.tscn"
fi
timeout 200 taskset -c 2,3 godot --headless --path "$B" --script native.gd > "$B/native.log" 2>&1
cat "$B/native.log"
