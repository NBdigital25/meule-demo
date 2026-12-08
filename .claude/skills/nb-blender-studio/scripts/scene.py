# Mise en scène Cycles d'ARPILLE : studio noir, bandes lumineuses, caméra, matériaux de qualité.
import bpy, math, sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/claude/watch/arpille.blend')
S=bpy.context.scene
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=int(sys.argv[-1]) if sys.argv[-1].isdigit() else 48
S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.max_bounces=8;S.cycles.transmission_bounces=6;S.cycles.glossy_bounces=4
S.render.resolution_x=1280;S.render.resolution_y=720;S.render.film_transparent=False
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(0.004,0.0045,0.005,1);W.node_tree.nodes['Background'].inputs[1].default_value=1
# matériaux
def P(name):
    m=bpy.data.materials[name];return m.node_tree.nodes['Principled BSDF'],m
b,_=P('titane_brosse');b.inputs['Roughness'].default_value=0.28;b.inputs['Anisotropic'].default_value=0.75;b.inputs['Base Color'].default_value=(0.55,0.56,0.58,1)
b,_=P('titane_poli');b.inputs['Roughness'].default_value=0.05;b.inputs['Base Color'].default_value=(0.62,0.63,0.65,1)
b,_=P('saphir');b.inputs['Roughness'].default_value=0.0;b.inputs['Transmission Weight'].default_value=1.0;b.inputs['IOR'].default_value=1.5;b.inputs['Base Color'].default_value=(1,1,1,1)
b,m=P('cadran')
# cadran soleillé : rugosité modulée par l'angle autour du centre
nt=m.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');at=nt.nodes.new('ShaderNodeMath');at.operation='ARCTAN2'
mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=240;sn=nt.nodes.new('ShaderNodeMath');sn.operation='SINE'
mp=nt.nodes.new('ShaderNodeMapRange');mp.inputs[3].default_value=0.18;mp.inputs[4].default_value=0.42;mp.inputs[1].default_value=-1;mp.inputs[2].default_value=1
nt.links.new(tc.outputs['Object'],sep.inputs[0]);nt.links.new(sep.outputs[1],at.inputs[0]);nt.links.new(sep.outputs[0],at.inputs[1]);nt.links.new(at.outputs[0],mul.inputs[0]);nt.links.new(mul.outputs[0],sn.inputs[0]);nt.links.new(sn.outputs[0],mp.inputs[0]);nt.links.new(mp.outputs[0],b.inputs['Roughness'])
b.inputs['Metallic'].default_value=0.6;b.inputs['Base Color'].default_value=(0.012,0.013,0.016,1)
# côtes de Genève sur les ponts
b,m=P('acier_mouvement');nt=m.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');wv=nt.nodes.new('ShaderNodeTexWave');wv.inputs['Scale'].default_value=0.9;wv.bands_direction='DIAGONAL'
mp=nt.nodes.new('ShaderNodeMapRange');mp.inputs[3].default_value=0.1;mp.inputs[4].default_value=0.38;nt.links.new(tc.outputs['Object'],wv.inputs['Vector']);nt.links.new(wv.outputs['Fac'],mp.inputs[0]);nt.links.new(mp.outputs[0],b.inputs['Roughness'])
# lumières de studio : bandes allongées = reflets nets sur le métal
def area(name,loc,size,energy,color=(1,1,1)):
    bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.name=name;l.data.shape='RECTANGLE';l.data.size,l.data.size_y=size;l.data.energy=energy;l.data.color=color
    d=Vector((0,0,0))-l.location;l.rotation_euler=d.to_track_quat('-Z','Y').to_euler();return l
area('cle',(-60,-40,90),(120,14),95000)
area('arriere',(0,130,50),(120,10),40000,(0.9,0.95,1))
area('face',(30,-150,10),(30,60),22000)
area('bande_g',(-110,10,20),(10,140),42000,(0.96,0.98,1))
area('bande_d',(110,-20,30),(8,120),18000)
area('dessous',(0,-90,-40),(90,6),6000,(1,0.95,0.9))
# caméra
bpy.ops.object.camera_add(location=(0,-160,120));cam=bpy.context.object;S.camera=cam;cam.data.lens=85;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=8
tgt=bpy.data.objects.new('cible',None);bpy.context.collection.objects.link(tgt);tc=cam.constraints.new('TRACK_TO');tc.target=tgt;tc.track_axis='TRACK_NEGATIVE_Z';tc.up_axis='UP_Y'
cam.data.dof.focus_object=tgt
# racine pour tourner toute la montre
root=bpy.data.objects.new('montre',None);bpy.context.collection.objects.link(root)
for o in bpy.data.objects:
    if o.type=='MESH' and o.parent is None: o.parent=root
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/watch/arpille_scene.blend')
print('scene ok')
