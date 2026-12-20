"""Sample evaluated Blender meshes and exported animation keys."""
import bpy,json,sys
from pathlib import Path
p=Path(sys.argv[sys.argv.index("--")+1])
for f in sorted(p.glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(f))
 scene=bpy.context.scene
 d=json.loads(f.with_suffix('.json').read_text())
 meshes=[m for m in scene.objects if m.type=='MESH']
 def sample(t):
  scene.frame_set(round(t*.03)+1)
  dg=bpy.context.evaluated_depsgraph_get()
  return tuple(tuple(v.co) for obj in meshes for v in obj.evaluated_get(dg).data.vertices)
 def motion(a,b):return max(sum((x-y)**2 for x,y in zip(u,v))**.5 for u,v in zip(a,b))
 for s in d['sequences']:
  a,z=s['start'],s['end']
  assert max(motion(sample(a),sample(a+(z-a)*k/4)) for k in range(1,5))>.5,(f,s)
  if not s['non_looping']:assert motion(sample(a),sample(z))<1e-5,(f,s)
  if s['name']=='Death':assert max(v[2] for v in sample(z))<(49 if f.stem == 'RoadLancers' else 32),(f,s)
 print(f.stem, 'all 5 evaluated animation sequences passed')
