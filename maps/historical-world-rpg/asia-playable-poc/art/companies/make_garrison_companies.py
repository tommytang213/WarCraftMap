"""Original Harbor Trials garrison company studies; Blender, no game assets."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Quaternion
P=Path(sys.argv[sys.argv.index("--")+1]);P.mkdir(parents=True,exist_ok=True)
profiles=[
 ('TownGuard','Town Guard',(.29,.35,.43),(.54,.46,.31),'guard'),
 ('HarborBowmen','Harbor Bowmen',(.48,.35,.18),(.51,.31,.25),'archer'),
 ('RoadLancers','Road Lancers',(.38,.33,.30),(.59,.21,.19),'rider'),
]
# Warcraft-space +Y is face, +Z is up; 96 units total height.
def generate(profile):
 key,label,cloth,trim,role=profile
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 palette=[cloth,trim,(.45,.28,.17),(.13,.075,.05),(.33,.21,.12),(.68,.58,.40),(.27,.28,.25)]
 mats=[]
 for i,col in enumerate(palette):
  m=bpy.data.materials.new(f'{key}_{i}');m.diffuse_color=(*col,1);mats.append(m)
 specs=[('Root',-1,(0,0,0)),('Hips',0,(0,0,43)),('Torso',1,(0,0,59)),('Head',2,(0,0,79)),('ArmL',2,(-13,0,68)),('ArmR',2,(13,0,68)),('LegL',1,(-6,0,42)),('LegR',1,(6,0,42))]
 mounted=role in ('dispatch','lancer','rider')
 def rider(v):
  x,y,z=v;return (x*.82,y*.85-3,z*.74+12) if mounted else v
 if mounted:
  specs=[(n,p,rider((x,y,z)) if i else (x,y,z)) for i,(n,p,(x,y,z)) in enumerate(specs)]
  specs += [('Pony',0,(0,0,30)),('PonyHead',8,(0,22,36))]+[(n,8,(x,y,28)) for n,x,y in [('HindL',-8,-14),('HindR',8,-14),('ForeL',-7,14),('ForeR',7,14)]]
 arm=bpy.data.armatures.new(key);rig=bpy.data.objects.new(key,arm);bpy.context.collection.objects.link(rig)
 bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 for name,parent,pos in specs:
  b=arm.edit_bones.new(name);b.head=pos;b.tail=(pos[0],pos[1],pos[2]+6)
  if parent>=0:b.parent=arm.edit_bones[specs[parent][0]]
 bpy.ops.object.mode_set(mode='OBJECT')
 geosets=[]
 def rings(r,mat,bone,sides=8):
  verts=[(x+rx*math.cos((j+.5)*2*math.pi/sides),y+ry*math.sin((j+.5)*2*math.pi/sides),z) for x,y,z,rx,ry in r for j in range(sides)]
  faces=[tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))]
  for i in range(len(r)-1):
   for j in range(sides):
    a=i*sides+j;b=i*sides+(j+1)%sides;faces.append((a,b,b+sides,a+sides))
  polygon(verts,faces,mat,bone)
 def polygon(verts,faces,mat,bone):
  mesh=bpy.data.meshes.new('Panel');mesh.from_pydata(verts,[],faces);mesh.update()
  ob=bpy.data.objects.new('Panel',mesh);bpy.context.collection.objects.link(ob);ob.data.materials.append(mats[mat])
  vg=ob.vertex_groups.new(name=specs[bone][0]);vg.add(list(range(len(verts))),1,'REPLACE');mod=ob.modifiers.new('Rigid skin','ARMATURE');mod.object=rig
  mesh.calc_loop_triangles()
  pp=[];nn=[];ff=[]
  for t in mesh.loop_triangles:
   ff.append([len(pp),len(pp)+1,len(pp)+2]);pp.extend(verts[i] for i in t.vertices);nn.extend([list(t.normal)]*3)
  geosets.append(dict(vertices=pp,normals=nn,triangles=ff,uv=[[(mat+.5)/8,.5]]*len(pp),bones=[bone]*len(pp),material=mat))
 def oval(x,y,z,rx,ry,rz,m,b):
  rings([(x,y,z-rz,rx*.55,ry*.55),(x,y,z-rz*.5,rx,ry),(x,y,z+rz*.55,rx*.94,ry*.94),(x,y,z+rz,rx*.54,ry*.54)],m,b)
 # Regionally keyed garments and very different equipment silhouettes.
 broad=role in ('shield','engineer','guard'); mounted=role in ('dispatch','lancer','rider')
 def ringmap(rows,m,b,s=8):
  rings([(*rider((x,y,z)),a*(.82 if mounted else 1),c*(.85 if mounted else 1)) for x,y,z,a,c in rows],m,b,s)
 def orb(x,y,z,a,c,d,m,b):
  oval(*rider((x,y,z)),a*(.82 if mounted else 1),c*(.85 if mounted else 1),d*(.74 if mounted else 1),m,b)
 def beam(a,b,rad,m,bone,points=6):
  from mathutils import Vector
  A=Vector(a);B=Vector(b);axis=(B-A).normalized()
  ref=Vector((0,0,1)) if abs(axis.z)<.9 else Vector((0,1,0))
  x=axis.cross(ref).normalized();y=axis.cross(x)
  verts=[tuple(c+rad*(math.cos(j*math.tau/points)*x+math.sin(j*math.tau/points)*y)) for c in (A,B) for j in range(points)]
  faces=[tuple(reversed(range(points))),tuple(range(points,2*points))]+[(j,(j+1)%points,(j+1)%points+points,j+points) for j in range(points)]
  polygon(verts,faces,m,bone)
 def rod(a,b,r,m,bone,points=6):
  beam(rider(a),rider(b),r*(.82 if mounted else 1),m,bone,points)
 hem={'shield':31,'bow':36,'dispatch':36,'engineer':25,'scout':42,'lancer':29,'guard':34,'archer':41,'rider':38}[role]
 for side,b in ((-1,6),(1,7)):
  x=side*(17 if mounted else 6)
  ringmap([(x,5,0,4,7),(x,3,8,4.3,5),(x,0,17,3.5,3.8)],4,b)
  ringmap([(x,1,16,4,4),(x,10 if mounted else 0,30,4.8,4.9),(side*8,0,42,5.2,5.1)],0,b)
  if role in ('bow','scout','engineer','archer'):
   for z in (12,15,18):ringmap([(x,0,z,4.4,4.5),(x,0,z+1.5,4.4,4.6)],5,b)
 ringmap([(0,0,hem,13 if broad else 11,8),(0,0,46,10.5,7),(0,0,50,9,6)],0,1)
 ringmap([(0,0,48,9,7),(0,0,64,13 if broad else 11,7),(0,0,73,9,5),(0,0,76,3.8,4)],0,2)
 ringmap([(0,0,48,10.7,8),(0,0,52,10.7,8)],1,2)
 rod((-5,7,72),(4,8,49),1.4,1,2)
 for side,b in ((-1,4),(1,5)):
  x=side*15
  ringmap([(side*19,3,42,3.2,3.1),(side*18,2,56,4,3.7),(x,1,68,4.8,4.9)],0,b)
  orb(side*19,3,41,3.1,3,3.5,2,b)
 orb(0,0,82,6,5.5,7.6,2,3);orb(0,-3,86,6.2,5.7,6.1,3,3)
 for side in (-1,1):orb(side*2.1,4.7,84,.8,.75,.55,3,3)
 orb(0,5,82,1.15,1.2,1.4,2,3)
 if role=='guard':
  # Broad woven shield, folded blue coat, segmented brim rather than heavy lamellar.
  ringmap([(0,0,87,9.4,7.8),(0,0,90,9.4,7.8),(0,0,95,6,5.7),(0,0,97,3.4,3.4)],6,3)
  for x,z in ((-5,64),(5,64),(-5,58),(5,58)):
   orb(x,6.5,z,4.8,1.4,2.7,1,2)
  orb(-19,9,45,13,3.0,14,4,4)
  orb(-19,10.5,45,10.9,1.5,11.5,5,4)
  for dz in (-6,0,6):
   rod((-27,11.3,45+dz),(-11,11.3,45+dz),.85,4,4)
  rod((19,6,39),(20,8,73),2.1,6,5,4)
 elif role=='archer':
  # Wide reed hat and tucked sleeves leave the lifted bow unmistakable.
  ringmap([(0,0,86,12,9),(0,0,88,11.7,9),(0,0,95,3.4,3.2)],5,3)
  orb(0,-5,84,5,3.7,6,1,3)
  drawn=[(-11,12,23),(-22,11,30),(-24,9,43),(-24,9,55),(-20,11,66),(-10,12,70)]
  for a,b in zip(drawn,drawn[1:]): rod(a,b,1.45,4,4)
  rod(drawn[0],drawn[-1],.55,5,4)
  rod((11,-9,42),(10,-10,72),3.9,1,2)
  for x in (7,10,13): rod((x,-10,66),(x,-11,80),.75,5,2)
  orb(9,-7,62,4.5,3.2,6.5,6,2)
 else:
  # Plain riding cap, folded red shoulder sash and a forward-leaning pennon.
  ringmap([(0,0,86,7.9,6.0),(0,0,89,8.4,6.4),(0,0,94,6,5.4)],4,3)
  rod((-8,7,71),(6,9,46),2.3,1,2)
  orb(-15,8,43,7.1,2.3,8.4,6,4)
  rod((20,-7,31),(20,26,98),1.35,4,5)
  rod((20,24,94),(20,31,108),1.9,6,5,4)
  polygon([rider(k) for k in ((20,23,94),(19,13,92),(18,7,84),(20,18,85))],[(0,1,2,3),(3,2,1,0)],1,5)
 if mounted:
  # Original chunky pony, distinct courier tack versus lancer caparison.
  oval(0,0,30,12,23,11,4,8);oval(0,-17,28,12,10,10,4,8)
  oval(0,15,33,10,12,12,4,8);oval(0,24,42,6.4,8.5,11,4,9)
  oval(0,32,48,6.1,10,6.5,4,9);oval(0,40,45,4.6,6,4.5,3,9)
  for x in (-3,3):oval(x,29,56,1.6,2,4.7,4,9)
  for idx,(x,y) in enumerate(((-8,-14),(8,-14),(-7,14),(7,14)),10):
   beam((x,y,29),(x,y+4,12),3.6,4,idx)
   beam((x,y+4,12),(x,y+5,4),2.25,4,idx)
   oval(x,y+6,2.2,3.3,4.8,2.9,3,idx)
  beam((0,-22,34),(0,-32,21),2.8,3,8);beam((0,-32,21),(0,-34,9),2.3,3,8)
  oval(0,-1,39,11,10,5,1,8)
  for x in (-10,10):oval(x,-4,32,3.5,12,7,0 if role=='lancer' else 1,8)
  if role=='rider':
   for x in (-10,10):oval(x,-2,35,3.2,9,5,0,8)
   beam((-4,38,47),(4,38,47),1.3,5,9)
 # ms intervals; cyclic first/last poses, no root motion during Walk.
 sequences=[('Stand',0,1600,False),('Walk',1800,2600,False),('Attack',2800,3500,True),('Spell',3700,4600,True),('Death',4800,6000,True)]
 keys={i:[] for i in range(len(specs))}; trans={0:[]}
 for seq,t0,t1,noloop in sequences:
  for j in range(5):
   u=j/4;t=t0+round(u*(t1-t0));s=math.sin(2*math.pi*u);pulse=math.sin(math.pi*u)
   angles=[0,0,2*s,2*s,2*s,-2*s,0,0]
   if seq=='Walk':angles=[0,0,2*s,2*s,-31*s,31*s,32*s,-32*s]
   if seq=='Attack':
    if role=='archer':angles=[0,0,-7*pulse,4*pulse,-51*pulse,-39*pulse,5*pulse,-5*pulse]
    elif role=='rider':angles=[0,0,20*pulse,-7*pulse,12*pulse,-45*pulse,0,0]
    else:angles=[0,0,15*pulse,-5*pulse,18*pulse,-100*pulse,5*pulse,-7*pulse]
   if seq=='Spell':angles=[0,0,-5*pulse,9*pulse,-70*pulse,-72*pulse,0,0]
   if seq=='Death':angles=[-88*u,0,5*pulse,6*pulse,16*pulse,-20*pulse,2*pulse,-2*pulse]
   if mounted:
    if seq=='Walk':
     angles=[0,0,3*s,2*s,-5*s,5*s,0,0,2*s,6*s,35*s,-35*s,-32*s,32*s]
    else:angles += [0,3*pulse,0,0,0,0]
   z=8*u if seq=='Death' else (2*abs(s) if seq=='Walk' else 0)
   trans[0].append([t,[0,0,z]])
   for i,(name,parent,pos) in enumerate(specs):
    q=Quaternion((1,0,0),math.radians(angles[i]))
    keys[i].append([t,[q.x,q.y,q.z,q.w]])
    pb=rig.pose.bones[name];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q
    f=round(t*.03)+1;pb.keyframe_insert('rotation_quaternion',frame=f);
    if i==0:pb.location=(0,z,0);pb.keyframe_insert('location',frame=f)
 # Merge palette islands into one skinned Warcraft geoset and rotate into +X facing.
 def turn(v):return [v[1],-v[0],v[2]]
 merged={k:[] for k in ('vertices','normals','triangles','uv','bones')}
 for g in geosets:
  off=len(merged['vertices'])
  for k in ('vertices','normals'):merged[k].extend(map(turn,g[k]))
  for k in ('uv','bones'):merged[k].extend(g[k])
  merged['triangles'].extend([[off+i for i in tr] for tr in g['triangles']])
 attachments=[dict(name=n,parent=b,pivot=turn(rider(v) if b else v)) for n,b,v in [
  ('Origin Ref',0,(0,0,0)),('Overhead Ref',3,(0,0,103)),('Head Ref',3,(0,0,84)),
  ('Chest Ref',2,(0,0,63)),('Hand Left Ref',4,(-19,2,41)),('Hand Right Ref',5,(19,2,41))]]
 data=dict(animation_padding=35,name=key,label=label,attachments=attachments,texture='war3mapImported\\HarborTrials\\'+key.lower()+'.blp',materials=[list(c) for c in palette],geosets=[merged],sequences=[dict(name=n,start=a,end=b,non_looping=l) for n,a,b,l in sequences],
 bones=[dict(name=n,parent=p,pivot=turn(v),rotation=[[t,*turn(q[:3]),q[3]] for t,q in keys[i]],translation=[[t,*turn(v)] for t,v in trans.get(i,[])]) for i,(n,p,v) in enumerate(specs)])
 (P/(key+'.json')).write_text(json.dumps(data,separators=(',',':')))
 bpy.context.scene.render.fps=30;bpy.context.scene.frame_end=181;bpy.context.scene.frame_set(1)
 from mathutils import Vector
 bpy.ops.object.camera_add(location=(151,265,150))
 camera=bpy.context.object
 camera.rotation_euler=(Vector((0,0,49 if mounted else 54))-camera.location).to_track_quat('-Z','Y').to_euler()
 camera.data.type='ORTHO';camera.data.ortho_scale=146 if mounted else 132
 sc=bpy.context.scene;sc.camera=camera;sc.render.engine='BLENDER_WORKBENCH'
 sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL'
 sc.render.resolution_x=520;sc.render.resolution_y=650;sc.render.resolution_percentage=100
 sc.render.filepath=str(P/(key+'.png'))
 if '--preview' in sys.argv:
  bpy.ops.wm.save_as_mainfile(filepath=str(P/(key+'.blend')))
  bpy.ops.render.render(write_still=True)
 with (P/(key+'.ppm')).open('wb') as f:
  f.write(b'P6\n128 16\n255\n')
  f.write(bytes(round(255*c) for _ in range(16) for x in range(128) for c in palette[min(x//16,6)]))
bpy.context.preferences.filepaths.save_version=0
for p in profiles:generate(p)
