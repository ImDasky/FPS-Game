"""Look development shader. Project the reflected view on a simplified opposite facade.
The office itself is traced through a single tinted pane. No baked camera image."""
import bpy
def film(t,q,upper):
    nodes=t.node_tree.nodes;link=t.node_tree.links.new
    for n in list(nodes):
        if n.type in ('BSDF_PRINCIPLED',):nodes.remove(n)
    nx=0
    def add(typ):
        nonlocal nx
        a=nodes.new('ShaderNode'+typ);a.location=(-2600+(nx//6)*240,800-(nx%6)*310);nx+=1
        return a
    def setv(i,v):
        if isinstance(v,(tuple,float,int)):i.default_value=v
        else:link(v,i)
    def ma(op,a,b):
        o=add('Math');o.operation=op;setv(o.inputs[0],a);setv(o.inputs[1],b);return o.outputs[0]
    def plus(a,b):return ma('ADD',a,b)
    def times(a,b):return ma('MULTIPLY',a,b)
    def mul(color,strength):
        o=add('VectorMath');o.operation='SCALE';setv(o.inputs[0],color);setv(o.inputs[3],strength);return o.outputs[0]
    def ramp(x,low,high):
        n=add('MapRange');setv(n.inputs[0],x);n.inputs[1].default_value=low;n.inputs[2].default_value=high;return n.outputs[0]
    def mix(a,b,f):
        n=add('MixRGB');setv(n.inputs[0],f);setv(n.inputs[1],a);setv(n.inputs[2],b);return n.outputs[0]
    def sep(v):
        n=add('SeparateXYZ');setv(n.inputs[0],v);return n.outputs[:]
    geo=add('NewGeometry')
    X,Y,Z=sep(geo.outputs['Position']);I,J,K=sep(geo.outputs['Incoming'])
    blur=q.outputs[0]
    depth=plus(Y,8.73)
    travel=ma('DIVIDE',depth,ma('MINIMUM',J,-.05))
    # Waviness affects the specular projection independently from dust and glass color
    x=plus(plus(X,times(I,travel)),times(plus(q.outputs[1],-.5),.29))
    z=plus(plus(Z,times(K,travel)),times(plus(q.outputs[2],-.5),.46))
    taper=times(.46,blur)
    sky=ramp(z,3.34,3.82)
    # A row of divided lights and fascia across the lane
    dx=ma('ABSOLUTE',plus(ma('FLOORED_MODULO',plus(x,2.07),1.16),-.58),0)
    line=times(ramp(dx,.50,.25),times(ramp(z,1.55,1.88),ramp(z,3.12,2.83)))
    band=times(ramp(z,3.17,3.29),ramp(z,3.54,3.4))
    skycol=mix((.25,.325,.41,1),(.135,.213,.30,1),ramp(z,4,11))
    wall=mix((.031,.044,.052,1),(.131,.154,.159,1),line)
    wall=mix(wall,(.089,.097,.093,1),band)
    wall=mix(wall,(.079,.073,.066,1),ramp(z,.27,-.25))
    reflected=mix(wall,skycol,sky)
    f=add('Fresnel');f.inputs[0].default_value=1.50
    rate=plus(.085,times(f.outputs[0],.68))
    dust=mix(reflected,(.148,.149,.137,1),taper)
    lum=mul(dust,plus(times(rate,2.18 if upper else 1.58),times(blur,.34)))
    transmission=ma('MAXIMUM',0,plus(.77 if not upper else .55,times(-1,plus(rate,times(blur,.43)))))
    col=mul((.82,.916,.874),transmission)
    t1=add('BsdfTransparent');setv(t1.inputs[0],col)
    e=add('Emission');setv(e.inputs[0],lum)
    both=add('AddShader');link(t1.outputs[0],both.inputs[0]);link(e.outputs[0],both.inputs[1])
    out=nodes['Material Output'];out.location=(both.location.x+240,0);link(both.outputs[0],out.inputs['Surface'])
    t.cycles.emission_sampling='NONE'
    return t
