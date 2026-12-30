"""Nonduplicating Godot optical binding candidate. Inherits all native geometry, materials and the baseline scene. Only the Far sections refer to the existing stock-source registered normal material. Does not patch, copy, or replace finished R1 resources; cannot mark visual or performance acceptance."""
from pathlib import Path
r=Path(__file__).resolve().parents[1]; p=r/'production'; stem='PF_Bramridge_PhysicalQuarryFloorPeriod.tscn'; m='MAT_Bramridge_FlatFallback.tres';assert (p/stem).is_file()and(p/m).is_file()
a=['[gd_scene load_steps=3 format=3]','',f'[ext_resource type="PackedScene" path="{stem}" id="1_base"]',f'[ext_resource type="Material" path="{m}" id="2_stock"]','','[node name="BramridgeOpticalTierFloorPeriod" instance=ExtResource("1_base")]','metadata/optical_variant = "Near: registered geometry residual. Far: registered original optical normal. Same geometry, albedo, ARM, UVs, seams and visibility."']
for z in range(4):
 for x in range(4):a+=['',f'[node name="Tile{x}{z}Far" parent="." index="{2*(x+4*z)+1}"]','material_override = ExtResource("2_stock")']
(p/'PF_Bramridge_OpticalTierFloorPeriod.tscn').write_text('\n'.join(a)+'\n')
