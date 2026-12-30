extends "res://civic-distant-building-drafts/distant_building_family.gd"
## Separate native original Weldmere J002 R1 seam-profile candidate; existing published original remains immutable.
## Only confirmed repeated internal vertical butt-valley stations in Near tier. Existing Far geometry stays exact.
func _shaft_box(role:String,label:String,w:float,d:float,y0:float,y1:float,rows:int,nx:int,nz:int)->void:
 super._shaft_box(role,label,w,d,y0,y1,rows,nx,nz)
 if not _near or building_form!=BuildingForm.RESIDENTIAL_GABLED_TERRACE:return
 if label!="Residential terrace real recessed vertical sash pattern" or w!=12.0 or d!=8.0 or y0!=.48 or y1!=9.20 or rows!=3 or nx!=6 or nz!=4:return
 for side in range(4):
  var yaw=PI*.5*side
  var width=w if side%2==0 else d;var depth=d if side%2==0 else w;var count=nx if side%2==0 else nz
  for j in range(1,count):
   var x=-width*.5+width/count*j
   # Existing front plane is never exceeded. Closed narrow same-finish backing at 6mm setback.
   # Corrects oversized V-profile from adjoining individual bevels, does not touch actual sash/reveals.
   _place(role,"Source-confirmed bay joint backing face%d seam%d"%[side,j],Vector3(x,(y0+y1)*.5,depth*.5-.047),Vector3(.040,y1-y0,.082),yaw)
