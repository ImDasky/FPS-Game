# Directional sky, layered clouds, skylight tint and practicals.
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.max_bounces=4
s.render.resolution_x=1056;s.render.resolution_y=660;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.38
w=bpy.data.worlds.new(place);w.use_nodes=True;s.world=w;tree=w.node_tree
pos=node('TexCoord').outputs['Normal']
z=node('SeparateXYZ',pos).outputs[2]
warm=i in (4,5,7);cold=i in (1,3,6)
horizon=(1,.58,.298,1) if warm else (.827,.909,.99,1)
high=(.115,.274,.507,1) if not cold else (.202,.323,.448,1)
skycolor=mix(horizon,high,remap(z,0,-.49))
cloud=remap(noise(3.9,7,scale(pos,(1,1,2.7))),.39 if cold else .46,.62)
put(tree.nodes['Background'].inputs[0],mix(skycolor,(.739,.701,.674,1) if warm else (.92,.955,1,1),cloud))
tree.nodes['Background'].inputs[1].default_value=val([.72,.68,.79,.53,.54,.72,.62,.392,.79,.76])
d=bpy.data.lights.new('Sun','SUN');d.energy=val([5.1,2.86,5.8,2.8,4.1,4.6,3.9,3.4,5,4.56]);d.angle=.084 if not cold else .146
d.color=(1,.611,.328) if warm else (1,.876,.719)
aim('Sun',d,((-1 if i%2 else 1)*6890,-4710,3190 if warm else 7140),(0,0,0))
lighting('Bounce',(0,-7150,5900),(0,0,1100),815,(.689,.819,1),9)
for j in [0,1]:
 lighting('Work light',((-1)**j*A*.37,(.25+j*.49)*L,H-659),(0,L*.54,1170),val([260,230,230,441,195,210,199,450,283,612]),(1,.596,.324) if i not in (3,4,9) else (.564,.774,1),2.51)
# Physical reference cameras at the approach, inside the opening and at touching distance.
def cam(name,p,target,lens):
 d=bpy.data.cameras.new(name);d.lens=lens;d.clip_start=.02;d.clip_end=280
 c=aim(tag+' '+name,d,p,target);return c
camx=val([4710,-5470,5280,6120,-5100,5300,-4600,5900,-6500,6950])
camy=-val([14630,15700,14800,17300,13500,18400,15500,16950,15140,20100])
s.camera=cam('Approach',(camx,camy,1610+surface(camx,camy)),(0,0,val([3190,3250,3400,4110,3100,3080,3490,4130,3680,3660])),val([25,26,24,26,22,27,25,24,24,27]))
cam('Inside',(-B*.43,591,1590),(964,L*.69,H*.34),23)
cam('Detail',(B-796,-1783,1480),(B+783,0,1390),37)
if i in (0,6):
 side=-1 if i==0 else 1
 cam('Verge',(side*2180,-8550,675),(side*4050,-4060,78),30)
elif i==9:cam('Verge',(6010,-8340,597),(7400,-5650,177),38)
elif i==4:cam('Verge',(-2540,-7810,487),(-3950,-5050,196),38)
else:cam('Verge',(-1290,-6050,544),(-2950,-3670,175),37)
