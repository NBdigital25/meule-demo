# Rendu des séquences ARPILLE. usage : python3 render_seq.py <seq> <i0> <i1> [samples]
#  A : apparition + rotation 3D (120 images)   B : éclaté (150)   C : immersion vers le balancier (72)
#  D : configurateur, 27 vues fixes (cadran x boîte x bracelet)
import bpy, math, sys, os
from mathutils import Vector
seq=sys.argv[-4] if len(sys.argv)>=5 and sys.argv[-4] in 'ABCD' else sys.argv[-3]
args=[a for a in sys.argv if a in('A','B','C','D') or a.isdigit()]
seq=args[0];i0=int(args[1]);i1=int(args[2]);spp=int(args[3]) if len(args)>3 else 32
bpy.ops.wm.open_mainfile(filepath='/home/claude/watch/arpille_scene.blend')
S=bpy.context.scene;S.cycles.samples=spp
OUT=f'/home/claude/watch/seq/{seq}';os.makedirs(OUT,exist_ok=True)
root=bpy.data.objects['montre'];cam=bpy.data.objects['Camera'];tgt=bpy.data.objects['cible']
L={n:bpy.data.objects[n] for n in ('cle','bande_g','bande_d','dessous','arriere','face')};E0={n:l.data.energy for n,l in L.items()}
parts=[o for o in bpy.data.objects if o.type=='MESH']
base={o.name:o.location.copy() for o in parts}
EXP={'fond':-52,'rotor':-40,'ponts':-28,'rubis':-28,'vis':-26.5,'rouages':-16,'echappement':-16,'mouvement':-5,'boite':0,'cadran':14,'aiguilles':24,'glace':36}
def ease(t):return t*t*(3-2*t)
def ss(a,b,t):return ease(max(0,min(1,(t-a)/(b-a))))
def straps(kind,slide=0.0,show=True):
    for o in parts:
        g=o.get('group','')
        if g.startswith('bracelet'):
            o.hide_render=not(show and g=='bracelet_'+kind)
            # les deux brins s'écartent le long de leur axe
            sgn=1 if ('haut' in o.name) else -1
            o.location=base[o.name]+Vector((0,sgn*slide,0))
def explode(e,tick):
    for o in parts:
        g=o.get('group','')
        if g in EXP: o.location=base[o.name]+Vector((0,0,EXP[g]*e))
    rots={'barillet':.05,'roue_centre':.2,'roue_moyenne':-1.4,'roue_secondes':6,'roue_echappement':-20}
    for n,k in rots.items():
        if n in bpy.data.objects: bpy.data.objects[n].rotation_euler.z=tick*k*0.08
    if 'balancier' in bpy.data.objects: bpy.data.objects['balancier'].rotation_euler.z=math.sin(tick*0.9)*0.8
    if 'rotor' in bpy.data.objects: bpy.data.objects['rotor'].rotation_euler.z=e*2.2
def hands(h=10,m=9,s=36):
    for n,a in (('aiguille_heures',((h%12)+m/60)/12),('aiguille_minutes',m/60),('aiguille_secondes',s/60)):
        bpy.data.objects[n].rotation_euler.z=-a*2*math.pi
def light(k):
    for n,l in L.items(): l.data.energy=E0[n]*k
def bbox_center(exclude_straps=True):
    bpy.context.view_layer.update();mn=Vector((1e9,)*3);mx=Vector((-1e9,)*3)
    for o in parts:
        if o.hide_render or (exclude_straps and o.get('group','').startswith('bracelet')):continue
        for c in o.bound_box:
            w=o.matrix_world@Vector(c);mn=Vector(map(min,mn,w));mx=Vector(map(max,mx,w))
    return (mn+mx)/2
def setcam(dist,yaw_cam=0,height=18,tx=None,ty=None,tz=None,lens=85,auto=True):
    c=bbox_center() if auto and tx is None else Vector((tx or 0,ty or 0,tz or 0))
    a=math.radians(yaw_cam);cam.location=(c.x+dist*math.sin(a),c.y-dist*math.cos(a),c.z+height);tgt.location=c;cam.data.lens=lens
def material(dial,case):
    import bpy as B
    d=B.data.materials['cadran'].node_tree.nodes['Principled BSDF'];c=B.data.materials['titane_brosse'].node_tree.nodes['Principled BSDF'];p=B.data.materials['titane_poli'].node_tree.nodes['Principled BSDF']
    ix=B.data.materials['index'].node_tree.nodes['Principled BSDF']
    d.inputs['Base Color'].default_value={'noir':(0.012,0.013,0.016,1),'ardoise':(0.06,0.075,0.09,1),'glacier':(0.62,0.64,0.66,1)}[dial]
    ix.inputs['Base Color'].default_value=(0.08,0.09,0.1,1) if dial=='glacier' else (0.85,0.85,0.86,1)
    cc={'titane':((0.55,0.56,0.58,1),0.28,0.75),'acier':((0.72,0.73,0.75,1),0.08,0.1),'noir':((0.05,0.05,0.055,1),0.34,0.6)}[case]
    c.inputs['Base Color'].default_value=cc[0];c.inputs['Roughness'].default_value=cc[1];c.inputs['Anisotropic'].default_value=cc[2]
    p.inputs['Base Color'].default_value=(0.06,0.06,0.065,1) if case=='noir' else (0.62,0.63,0.65,1)
# montre debout, cadran vers la caméra (axe de la montre = -Y monde)
UP=math.radians(90)
for i in range(i0,i1):
    f=f'{OUT}/{i+1:04d}.png'
    if os.path.exists(f):continue
    if seq=='A':
        n=120;t=i/(n-1)
        light(0.02+0.98*ss(0,.35,t));straps('cuir',0,True);explode(0,i);hands(10,9,36+t*20)
        root.rotation_euler=(UP-math.radians(12)*(1-t),0,math.radians(-28+388*ease(t)))   # un tour complet et un peu plus, se pose de 3/4
        setcam(230-55*ease(t),0,22-10*t)
    elif seq=='B':
        n=150;t=i/(n-1)
        gm=bpy.data.materials['saphir'].node_tree.nodes['Principled BSDF'];gm.inputs['Specular IOR Level'].default_value=0.05 if i<46 else 0.5
        light(1);e=ss(.12,.85,t);straps('cuir',60*ss(0,.3,t),t<.3);explode(e,i);hands(10,9,56)
        root.rotation_euler=(UP,0,math.radians(0+62*ease(t)))
        setcam(175+95*ss(.1,.85,t),0,18+30*ease(t),lens=85-10*ease(t))
    elif seq=='C':
        n=72;t=i/(n-1)
        light(1);straps('cuir',60,False);explode(1,150+i);hands(10,9,56)
        root.rotation_euler=(UP,0,math.radians(62+40*ease(t)))
        # la caméra plonge vers le balancier (~ -4.4,-7.2 dans le repère montre, couche échappement)
        bal=bpy.data.objects['balancier'];bpy.context.view_layer.update();p=bal.matrix_world.translation
        setcam((270)*(1-ease(t))+40*ease(t),0,48*(1-ease(t))+6*ease(t),p.x*ease(t),p.y*ease(t),-2*(1-ease(t))+p.z*ease(t),70+35*ease(t))
    elif seq=='D':
        dials=['noir','ardoise','glacier'];cases=['titane','acier','noir'];sts=['cuir','caoutchouc','titane']
        d=dials[i//9];c=cases[(i//3)%3];s=sts[i%3];f=f'{OUT}/{d}_{c}_{s}.png'
        if os.path.exists(f):continue
        light(1);material(d,c);straps(s,0,True);explode(0,0);hands(10,9,36)
        root.rotation_euler=(UP,0,math.radians(26));setcam(240,0,16)
    S.render.filepath=f;bpy.ops.render.render(write_still=True);print('rendu',f,flush=True)
