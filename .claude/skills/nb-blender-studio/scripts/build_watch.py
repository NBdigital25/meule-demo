# ARPILLE Monolithe 41 — construction procédurale (Blender 5.3, bpy). Unité : 1 = 1 mm.
# Toutes les pièces sont nommées et rangées par couche (z) pour l'éclaté dans Three.js.
import bpy, bmesh, math
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
PARTS=[]

def mat(name,color,metal=0.0,rough=0.4,alpha=1.0,trans=0.0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
    if trans>0:
        b.inputs['Transmission Weight'].default_value=trans;b.inputs['IOR'].default_value=1.77
    if alpha<1: b.inputs['Alpha'].default_value=alpha
    return m

M={ 'ti':mat('titane_brosse',(0.62,0.62,0.64),1,0.32),
    'tipol':mat('titane_poli',(0.7,0.7,0.72),1,0.08),
    'steel':mat('acier_mouvement',(0.78,0.78,0.8),1,0.18),
    'gold':mat('laiton_rouages',(0.86,0.66,0.38),1,0.22),
    'ruby':mat('rubis',(0.55,0.02,0.06),0,0.05,trans=0.6),
    'dial':mat('cadran',(0.012,0.012,0.014),0.2,0.35),
    'index':mat('index',(0.85,0.85,0.86),1,0.12),
    'lume':mat('lume',(0.82,0.86,0.80),0,0.5),
    'glass':mat('saphir',(1,1,1),0,0.0,trans=1.0),
    'plate':mat('platine',(0.66,0.67,0.69),1,0.42),
    'strap':mat('bracelet_cuir',(0.05,0.04,0.035),0,0.62),
    'rubber':mat('bracelet_caoutchouc',(0.03,0.03,0.035),0,0.75),
    'blue':mat('vis_bleuies',(0.05,0.12,0.42),1,0.25),
    'red':mat('aiguille_seconde',(0.72,0.08,0.06),0.3,0.3)}

def obj(o,name,m,layer,group):
    o.name=name;o.data.name=name
    if m: o.data.materials.clear();o.data.materials.append(m)
    o['layer']=layer;o['group']=group;PARTS.append(o);return o

def cyl(name,r,h,z,m,layer,group,verts=96,x=0,y=0,bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=h,location=(x,y,z+h/2))
    o=bpy.context.object
    if bevel>0:
        bm=o.modifiers.new('bev','BEVEL');bm.width=bevel;bm.segments=3;bm.limit_method='ANGLE'
    bpy.ops.object.shade_smooth_by_angle() if hasattr(bpy.ops.object,'shade_smooth_by_angle') else bpy.ops.object.shade_smooth()
    return obj(o,name,m,layer,group)

def ring(name,r_out,r_in,h,z,m,layer,group,verts=128,bevel=0.0):
    o=cyl(name,r_out,h,z,m,layer,group,verts,bevel=bevel)
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r_in,depth=h*3,location=(0,0,z+h/2))
    c=bpy.context.object;mod=o.modifiers.new('bool','BOOLEAN');mod.object=c;mod.operation='DIFFERENCE'
    bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='bool');bpy.data.objects.remove(c)
    return o

def gear(name,teeth,module,h,z,x,y,m,layer,group,hub=0.0,spokes=0):
    # profil de roue dentée (dent trapézoïdale), extrudé
    rp=teeth*module/2;ra=rp+module;rf=rp-1.25*module
    bm=bmesh.new();pts=[]
    for i in range(teeth):
        a0=2*math.pi*i/teeth;st=2*math.pi/teeth
        for f,r in ((0.0,rf),(0.18,rf),(0.32,ra),(0.68,ra),(0.82,rf)):
            a=a0+f*st;pts.append((x+r*math.cos(a),y+r*math.sin(a)))
    vb=[bm.verts.new((px,py,z)) for px,py in pts]
    f=bm.faces.new(vb);r=bmesh.ops.extrude_face_region(bm,geom=[f])
    for v in [e for e in r['geom'] if isinstance(e,bmesh.types.BMVert)]: v.co.z+=h
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    obj(o,name,m,layer,group)
    if spokes:
        # évidements entre les bras
        for k in range(spokes):
            a=2*math.pi*k/spokes+math.pi/spokes;rr=(rf*0.62+hub)/2
            bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=(rf*0.62-hub)/2*0.95,depth=h*4,location=(x+rr*math.cos(a),y+rr*math.sin(a),z+h/2))
            c=bpy.context.object;md=o.modifiers.new('b','BOOLEAN');md.object=c;md.operation='DIFFERENCE'
            bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='b');bpy.data.objects.remove(c)
    o['rp']=rp;return o

def box(name,dx,dy,dz,loc,m,layer,group,bevel=0.3,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.scale=(dx,dy,dz)
    bpy.ops.object.transform_apply(scale=True)
    if bevel>0: md=o.modifiers.new('bev','BEVEL');md.width=bevel;md.segments=4
    return obj(o,name,m,layer,group)

# ---------------- BOÎTE (z de -5 à +6) ----------------
R=20.5  # rayon boîte 41 mm
def lathe(name,prof,m,layer,group,steps=160):
    bm=bmesh.new();vs=[bm.verts.new((r,0,z)) for r,z in prof]
    for a,b in zip(vs,vs[1:]+vs[:1]): bm.edges.new((a,b))
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    sc=o.modifiers.new('screw','SCREW');sc.axis='Z';sc.steps=steps;sc.render_steps=steps;sc.use_merge_vertices=True;sc.use_normal_calculate=True
    o.modifiers.new('ws','WEIGHTED_NORMAL') if False else None
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier='screw');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=0.001);bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT');bpy.ops.object.shade_smooth_by_angle(angle=0.6) if hasattr(bpy.ops.object,'shade_smooth_by_angle') else bpy.ops.object.shade_smooth();o.select_set(False)
    return obj(o,name,m,layer,group)
# carrure : flancs bombés, chanfreins polis
lathe('carrure',[(16.2,-4.6),(19.2,-4.6),(20.3,-4.0),(20.85,-2.6),(21.0,-0.5),(21.0,2.2),(20.7,3.6),(20.0,4.4),(16.2,4.4)],M['ti'],3,'boite')
lathe('lunette',[(17.3,4.35),(20.05,4.35),(20.0,4.9),(19.2,5.7),(18.0,6.05),(17.3,6.05)],M['tipol'],7,'boite')
# cornes : profil latéral courbe (plan YZ) extrudé en X, arêtes adoucies
def lug(name,sx,sy):
    prof=[(15.5,3.6),(19.5,3.3),(23.6,1.9),(25.6,0.2),(26.0,-1.4),(25.4,-2.6),(23.0,-3.4),(19.0,-4.2),(15.5,-4.4)]
    bm=bmesh.new();vs=[bm.verts.new((sx*8.4-2.1,sy*y,z)) for y,z in prof];f=bm.faces.new(vs if sy>0 else vs[::-1])
    r=bmesh.ops.extrude_face_region(bm,geom=[f])
    for v in [e for e in r['geom'] if isinstance(e,bmesh.types.BMVert)]: v.co.x+=4.2
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    md=o.modifiers.new('bev','BEVEL');md.width=0.7;md.segments=4;md.limit_method='ANGLE'
    return obj(o,name,M['ti'],3,'boite')
for sx in (-1,1):
    for sy in (-1,1): lug(f'corne_{sx}_{sy}',sx,sy)
# couronne cannelée
cr=gear('couronne',40,0.22,3.4,0,0,0,M['tipol'],3,'boite')
cr.rotation_euler=(0,math.pi/2,0);cr.location=(R+0.3,0,-0.2)
cap=cyl('couronne_tete',3.9,0.5,0,M['tipol'],3,'boite',verts=64,bevel=0.2);cap.rotation_euler=(0,math.pi/2,0);cap.location=(R+3.7,0,-0.2)
cyl('tige_couronne',0.7,4,-1,M['steel'],3,'boite',verts=24);bpy.context.object.rotation_euler=(0,math.pi/2,0);bpy.context.object.location=(R-1.5,0,-0.2)
cyl('glace_saphir',17.6,1.2,5.6,M['glass'],8,'glace',bevel=0.2)
ring('fond_vis',R-0.4,13.5,1.2,-5.8,M['ti'],0,'fond',bevel=0.4)
cyl('fond_saphir',13.6,0.8,-5.6,M['glass'],0,'fond')

# ---------------- MOUVEMENT (calibre A-01) z de -4.2 à +1.5 ----------------
cyl('platine',15.6,1.2,-1.0,M['plate'],4,'mouvement',bevel=0.15)
# barillet (2 h), rouages, échappement, balancier (7-8 h)
gear('barillet',80,0.16,1.4,-2.6,-5.2,4.0,M['gold'],2,'rouages',hub=1.2,spokes=0)
gear('roue_centre',64,0.16,0.4,-2.4,0,0,M['gold'],2,'rouages',hub=0.8,spokes=5)
gear('roue_moyenne',60,0.12,0.4,-2.6,3.9*0+4.6,2.2,M['gold'],2,'rouages',hub=0.6,spokes=5)
gear('roue_secondes',56,0.12,0.4,-2.4,6.4,-2.6,M['gold'],2,'rouages',hub=0.5,spokes=4)
gear('roue_echappement',20,0.18,0.3,-2.6,3.6,-6.6,M['steel'],2,'echappement',hub=0.3,spokes=0)
ring('balancier',4.2,3.6,0.35,-2.8,M['gold'],2,'echappement')
bpy.context.object.location=(-4.4,-7.2,0)
for k in range(4):
    a=k*math.pi/2;box(f'bras_balancier_{k}',7.6,0.35,0.3,(-4.4,-7.2,-2.6),M['gold'],2,'echappement',bevel=0.05,rot=(0,0,a/2))
# spiral (spirale d'Archimède)
bm=bmesh.new();prev=None
for i in range(600):
    t=i/600*9*2*math.pi;r=0.6+t*0.055;v=bm.verts.new((-4.4+r*math.cos(t),-7.2+r*math.sin(t),-2.95))
    if prev: bm.edges.new((prev,v))
    prev=v
me=bpy.data.meshes.new('spiral');bm.to_mesh(me);bm.free();sp=bpy.data.objects.new('spiral',me);bpy.context.collection.objects.link(sp)
sp.modifiers.new('sk','SKIN');sp.modifiers.new('ss','SUBSURF').levels=1
for v in sp.data.skin_vertices[0].data: v.radius=(0.05,0.05)
obj(sp,'spiral',M['steel'],2,'echappement')
# ponts (côtes de Genève en texture dans le navigateur)
def bridge(name,pts,w,z,h):
    bm=bmesh.new();sides=[]
    for i in range(len(pts)-1):
        a=Vector((*pts[i],0));b=Vector((*pts[i+1],0));d=(b-a).normalized();n=Vector((-d.y,d.x,0))*w/2
        sides.append((a+n,b+n,b-n,a-n))
    for q in sides:
        vs=[bm.verts.new((p.x,p.y,z)) for p in q];bm.faces.new(vs)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=0.01)
    r=bmesh.ops.extrude_face_region(bm,geom=list(bm.faces))
    for v in [e for e in r['geom'] if isinstance(e,bmesh.types.BMVert)]: v.co.z+=h
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    md=o.modifiers.new('bev','BEVEL');md.width=0.25;md.segments=3
    return obj(o,name,M['steel'],1,'ponts')
bridge('pont_barillet',[(-12,9),(-5.2,4.0),(1,10.5)],6.0,-4.0,1.0)
bridge('pont_rouages',[(-1.5,-1),(4.6,2.2),(6.4,-2.6),(10.5,-6)],4.2,-3.8,0.9)
bridge('coq_balancier',[(-11,-11),(-4.4,-7.2)],3.6,-3.9,0.9)
for i,(x,y) in enumerate([(-5.2,4.0),(0,0),(4.6,2.2),(6.4,-2.6),(3.6,-6.6),(-4.4,-7.2),(-9,8),(9,-5)]):
    cyl(f'rubis_{i}',0.55,0.35,-4.1,M['ruby'],1,'rubis',verts=24,x=x,y=y)
for i,(x,y) in enumerate([(-10.5,8.5),(0.5,9.5),(9.6,-5.2),(-9.6,-10)]):
    cyl(f'vis_{i}',0.75,0.4,-4.15,M['blue'],1,'vis',verts=24,x=x,y=y)
# masse oscillante (rotor) en demi-lune
o=ring('rotor',15.0,4.0,0.9,-5.2,M['ti'],0,'rotor',bevel=0.2)
bpy.ops.mesh.primitive_cube_add(size=40,location=(0,-20,-5));c=bpy.context.object
md=o.modifiers.new('b','BOOLEAN');md.object=c;md.operation='DIFFERENCE';bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='b');bpy.data.objects.remove(c)
cyl('axe_rotor',4.2,1.0,-5.25,M['ti'],0,'rotor',verts=48)

# ---------------- CADRAN ET AIGUILLES ----------------
cyl('cadran',16.6,0.4,0.6,M['dial'],5,'cadran',verts=128)
ring('rehaut',17.4,16.2,1.6,0.9,M['ti'],5,'cadran',bevel=0.1)
for i in range(12):
    a=math.pi/2-i*math.pi/6;r=13.6;L=3.4 if i%3==0 else 2.6;W=1.2 if i%3==0 else 0.8
    box(f'index_{i}',W,L,0.5,(r*math.cos(a),r*math.sin(a),1.25),M['index'],5,'cadran',bevel=0.12,rot=(0,0,a-math.pi/2))
for i in range(60):
    if i%5==0: continue
    a=math.pi/2-i*math.pi/30;box(f'minute_{i}',0.18,0.8,0.1,(15.6*math.cos(a),15.6*math.sin(a),1.05),M['index'],5,'cadran',bevel=0)
def hand(name,length,width,z,ang,m,tail=2.5):
    bm=bmesh.new();rz=0.22
    T=bm.verts.new((0,length,z+rz*0.6));B=bm.verts.new((0,-tail,z+rz*0.6))
    l1=bm.verts.new((-width/2,-tail*0.4,z));r1=bm.verts.new((width/2,-tail*0.4,z));c=bm.verts.new((0,0,z+rz))
    lb=bm.verts.new((-width*0.35,-tail,z));rb=bm.verts.new((width*0.35,-tail,z))
    for f in ((B,lb,l1,c),(B,c,r1,rb),(c,l1,T),(c,T,r1)): bm.faces.new(f)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    so=o.modifiers.new('sol','SOLIDIFY');so.thickness=0.18;so.offset=-1
    o.rotation_euler=(0,0,ang);return obj(o,name,m,6,'aiguilles')
hand('aiguille_heures',10.0,2.2,1.9,math.radians(-300),M['index'])
hand('aiguille_minutes',14.8,1.7,2.25,math.radians(-60),M['index'])
hand('aiguille_secondes',15.6,0.3,2.6,math.radians(-200),M['red'],tail=4)
cyl('canon',0.9,1.2,1.8,M['index'],6,'aiguilles',verts=32)

# ---------------- BRACELETS (3 variantes, groupes séparés) ----------------
def strap(name,m,sign,group,thick=3.2):
    bm=bmesh.new();rows=[];N=40
    for i in range(N+1):
        t=i/N;y=sign*(23.5+t*56);z=-1.4-(t**1.6)*24;w=10.0-3.0*t
        rows.append([bm.verts.new((x*w,y,z)) for x in (-1,-0.97,0.97,1)])
    for a,b in zip(rows,rows[1:]):
        for k in range(3):
            q=(a[k],a[k+1],b[k+1],b[k]);bm.faces.new(q if sign>0 else q[::-1])
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    so=o.modifiers.new('sol','SOLIDIFY');so.thickness=thick;so.offset=0;bv=o.modifiers.new('bev','BEVEL');bv.width=1.1;bv.segments=4
    o.modifiers.new('ss','SUBSURF').levels=2
    return obj(o,name,m,3,group)
for s,n in ((1,'haut'),(-1,'bas')):
    strap(f'cuir_{n}',M['strap'],s,'bracelet_cuir')
    strap(f'caoutchouc_{n}',M['rubber'],s,'bracelet_caoutchouc',thick=3.8)
# bracelet titane articulé : maillons le long de la même courbe
for s,n in ((1,'haut'),(-1,'bas')):
    for i in range(13):
        t=(i+0.5)/13;y=s*(25+t*56);z=-1.6-(t**1.6)*24;dz=-(1.6*t**0.6)*24/56*s
        ang=math.atan2(-1.6*(t**0.6)*24/56,1)*s
        box(f'maillon_{n}_{i}',19.0,3.9,3.4,(0,y,z),M['ti'],3,'bracelet_titane',bevel=0.7,rot=(ang,0,0))
        box(f'maillon_c_{n}_{i}',7.0,4.1,3.6,(0,y,z+0.05),M['tipol'],3,'bracelet_titane',bevel=0.6,rot=(ang,0,0))

# appliquer modificateurs et exporter
for o in list(bpy.data.objects):
    if o.type!='MESH': continue
    bpy.context.view_layer.objects.active=o;o.select_set(True)
    for md in list(o.modifiers):
        try: bpy.ops.object.modifier_apply(modifier=md.name)
        except Exception as e: print('mod',o.name,e)
    o.select_set(False)
# joindre les bras au balancier, origines au centre des pièces tournantes
bpy.ops.object.select_all(action='DESELECT')
bal=bpy.data.objects['balancier']
for o in bpy.data.objects:
    if o.name.startswith('bras_balancier'): o.select_set(True)
bal.select_set(True);bpy.context.view_layer.objects.active=bal;bpy.ops.object.join()
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type=='MESH' and (o.get('group') in ('rouages','echappement') or o.name.startswith('rubis') or o.name.startswith('vis_')):
        o.select_set(True)
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS')
bpy.ops.object.select_all(action='DESELECT')
print('pieces',len([o for o in bpy.data.objects if o.type=='MESH']))
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/watch/arpille.blend')
bpy.ops.export_scene.gltf(filepath='/home/claude/watch/site/arpille.glb',export_format='GLB',export_extras=True,export_apply=True,export_yup=True)
print('ok export')
