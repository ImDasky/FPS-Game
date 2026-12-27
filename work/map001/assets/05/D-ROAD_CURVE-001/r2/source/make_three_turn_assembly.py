"""Three actual modular curves, plus independent, unmodified straight entrance and exit bays. No new baseline count."""
import argparse,math
from pathlib import Path
from make_prefabs import coords,num
from build_curve import PHI
def move(p,yaw,off):
 x,t=off;c=math.cos(yaw);s=math.sin(yaw);return (p[0]+c*x-s*t,p[1]+s*x+c*t)
def node(name,parent,ref=None,pos=(0,0),angle=0.):
 return ['',('[node name="'+name+'" type="Node3D" parent="'+parent+'"]')if ref is None else('[node name="'+name+'" parent="'+parent+'" instance=ExtResource("'+ref+'")]'),'position = Vector3('+coords([pos[0],0,-pos[1]])+')','rotation = Vector3(0, '+num(angle)+', 0)']
def straight(lines,name,pos,angle):
 lines+=node(name,'.',None,pos,angle)
 for role,kind,loc,y in [('Road','road',(-4,0),0),('InnerCurb','curb',(4,0),0),('InnerWalk','walk',(4,0),0),('OuterCurb','curb',(-4,4),math.pi),('OuterWalk','walk',(-4,4),math.pi)]:lines+=node(role,name,kind,loc,y)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);u=ap.parse_args().out
 a=['[gd_scene load_steps=5 format=3]','[ext_resource type="PackedScene" path="res://palmer/PF_URB_Palmer_Turn_4m.tscn" id="bend"]']
 a+=['[ext_resource type="PackedScene" path="res://'+ref+'.tscn" id="'+k+'"]'for k,ref in [('road','D-ROAD-001'),('curb','D-CURB-001'),('walk','D-SIDEWALK-001')]];a+=['','[node name="PalmerThreeBendTest" type="Node3D"]'];p=(4.,0.);yaw=0.;straight(a,'EntryOriginal',(4.,-4.),0.)
 for i in range(3):
  a+=node('Turn'+str(i),'.','bend',move(p,yaw,(-4.,0.)),yaw);p=move(p,yaw,(.5,4.));yaw-=PHI
 straight(a,'ExitOriginal',p,yaw);(u/'PF_Map001_Palmer_Three_Turns.tscn').write_text('\n'.join(a)+'\n')
if __name__=='__main__':main()
