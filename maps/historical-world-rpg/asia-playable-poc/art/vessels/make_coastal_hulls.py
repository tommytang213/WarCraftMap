"""Original commissioned vessels; Blender background, with optional --preview."""
import bpy, json, math, sys
from pathlib import Path
from mathutils import Vector, Quaternion
from math import sin, cos, pi
out=Path(sys.argv[sys.argv.index("--")+1]); out.mkdir(parents=True,exist_ok=True)
assets=(
    ("coastal_packet", "Harbor Trials Coastal Packet", 1.14, .28, .16, 4),
    ("harbor_escort", "Harbor Trials Harbor Escort", 1.44, .31, .22, 5),
    ("ocean_merchant_junk", "Harbor Trials Ocean Merchant Junk", 1.64, .55, .31, 6),
)
colors = {
  'hull0':(55,33,25),'hull1':(92,48,30),'hull2':(119,68,42),'plank':(128,91,56),
  'rail':(48,45,36),'oar':(103,72,43),'dark':(40,36,28),'rope':(160,127,79),
  'cream':(221,192,140),'cream2':(204,173,115),'rust':(167,111,75),'rust2':(143,87,57),
  'jade':(48,126,116),'yellow':(225,169,69),'black':(31,44,45),'red':(173,57,44),
  'sack':(189,157,102),'sack2':(153,122,77),'crate':(127,99,55),'mat':(151,111,57),
  'indigo':(56,80,103),'sea_green':(78,121,92),'rivets':(139,128,106),'guard':(96,111,96),'guard2':(66,82,73),'water':(65,115,125),
}
names=list(colors)
def srgb(i):
    x=i/255
    return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
# Exact color atlas shader swatches, original procedural stipple around the safe UV centers.
dim=64
ppm=bytearray()
for y in range(dim):
    for x in range(dim):
        u=(y//16)*8+x//8; rgb=colors[names[min(u,len(names)-1)]]
        shade=(0,0,1,-1)[(x+3*y)%4]
        ppm.extend(max(0,min(255,t+shade)) for t in rgb)

def setting():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats={}
    for k,rgb in colors.items():
        m=bpy.data.materials.new(k); m.use_nodes=True
        c=tuple(map(srgb,rgb))+(1,)
        m.diffuse_color=c
        shader=m.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Base Color'].default_value=c
        shader.inputs['Roughness'].default_value=.82
        mats[k]=m
    return mats

parts=[]
def mesh(name,verts,faces,colorset,mats,bone=0,two=False):
    m=bpy.data.meshes.new(name); m.from_pydata(verts,[],faces); m.update()
    o=bpy.data.objects.new(name,m); bpy.context.collection.objects.link(o)
    keys=list(dict.fromkeys(colorset))
    for k in keys: m.materials.append(mats[k])
    uv=m.uv_layers.new()
    for poly,key in zip(m.polygons,colorset):
        poly.material_index=keys.index(key)
        j=names.index(key); u=((j%8)*8+4)/64; v=((j//8)*16+8)/64
        for k in poly.loop_indices: uv.data[k].uv=(u,1-v)
    parts.append((o,bone,two))
    return o
def box(name,x,y,z,a,b,c,k,ms,bone=0):
    pts=[(x+i*a/2,y+j*b/2,z+q*c/2) for i,j,q in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
    return mesh(name,pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],[k]*6,ms,bone)
def pole(name,p,q,r,k,ms,bone=0,facets=6,r_end=None):
    d=Vector(q)-Vector(p); uu=d.normalized().cross(Vector((0,1,0))).normalized()
    if uu.length<0.01: uu=d.normalized().cross(Vector((1,0,0))).normalized()
    vv=d.normalized().cross(uu)
    rs=(r,r if r_end is None else r_end)
    vs=[tuple(Vector(x)+rs[j]*(cos(t*2*pi/facets)*uu+sin(t*2*pi/facets)*vv)) for j,x in enumerate((p,q)) for t in range(facets)]
    fs=[tuple(reversed(range(facets))),tuple(range(facets,2*facets))]
    fs.extend((i,(i+1)%facets,(i+1)%facets+facets,i+facets) for i in range(facets))
    return mesh(name,vs,fs,[k]*len(fs),ms,bone)
def hull(ms,L,B,D,mode):
    shapes={
      4:[(-1,.41,1.22),(-.73,.77,1.06),(-.21,1,1),(.33,.87,.98),(.73,.50,1.14),(1,.08,1.56)],
      5:[(-1,.47,1.40),(-.75,.77,1.13),(-.24,.96,1),(.28,1,.98),(.76,.64,1.12),(1,.11,1.59)],
      6:[(-1,.81,1.77),(-.76,.97,1.47),(-.28,1,1.14),(.29,.96,1.08),(.74,.67,1.25),(1,.15,1.67)],
    }[mode]
    rings=[(x*L,width*B,z*D) for x,width,z in shapes]
    pts=[]
    for x,b,z in rings:
        pts.extend([(x,b,z),(x,b*.80,z-.12),(x,b*.58,-D*.37),(x,-b*.58,-D*.37),(x,-b*.80,z-.12),(x,-b,z)])
    fs=[]; ks=[]
    for i in range(len(rings)-1):
        for j,mat in enumerate(('hull2','hull1','hull0','hull1','hull2','plank')):
            a=i*6+j;b=i*6+(j+1)%6
            fs.append((b,a,a+6,b+6));ks.append(mat)
    fs += [tuple(range(6)),tuple(reversed(range(6*(len(rings)-1),6*len(rings))))]
    ks+=['hull1','hull1']; mesh("Chined hull and cambered deck",pts,fs,ks,ms)
    trim={4:'sea_green',5:'indigo',6:'red'}[mode]
    for side in (-1,1):
        for j,(a,b) in enumerate(zip(rings,rings[1:])):
            x,y,z=a; x2,y2,z2=b
            pole("Sheer rail",(x,side*y,z+.027),(x2,side*y2,z2+.027),.027,trim,ms)
            if mode in (5,6) and j>0:
                pole("Oiled reinforcement wale",(x,side*y*.94,z-.055),(x2,side*y2*.94,z2-.055),.03,'rail',ms)
    for j in range(8):
        x=-L*.72+j*L*.19
        w=B*(.92-.28*abs(x/L))
        pole("Deck seam",(x,-w,D*.97+.006),(x,w,D*.97+.006),.009,'rope',ms,facets=4)
    pole("Sternpost and rudder",(-L,0,D*1.7),(-L-.067,0,-D*.44),.031,'rail',ms)
    box("Broad rudder blade",-L-.077,0,0,.18,.05,.49 if mode==6 else .33,'hull2',ms)
    if mode==4:
        for j in range(4):
            x=-L*.63+j*L*.30
            pole("Open boat thwart",(x,-B*.82,D+.07),(x,B*.82,D+.07),.028,'oar',ms)
    return rings

def rig(ms,x,base,height,foot,head,lean,mode,bone,offset,style):
    pole("Tapered mast",(x,0,base),(x+lean,.017,base+height+.11),.033,'oar',ms,bone,r_end=.016)
    curve=.19 if mode!=4 else .21
    verts=[]; faces=[]; ks=[]
    for j in range(6):
        t=j/5; z=base+.20+height*t*.79; width=foot+(head-foot)*t
        for i in range(4):
            u=i/3; xx=x+lean*t+offset+width*u
            y=.053+(sin(pi*u)*curve*(.65+.35*sin(pi*t))+u*.24)*(1-.31*t)
            verts.append((xx,y,z+u*(.19-.05*t)))
    for j in range(5):
        for i in range(3):
            q=j*4+i
            faces.append((q,q+1,q+5,q+4))
            ks.append(style[j%2])
    mesh("Battened fore-and-aft sail",verts,faces,ks,ms,bone,True)
    for j in range(6):
        for i in range(3):
            q=j*4+i
            pole("Bamboo sail batten",verts[q],verts[q+1],.015,'rope',ms,bone,4)
    for c in (-1,1):
        pole("Mast stay",(x- .36,c*.25,base),(x+lean,0,base+height*.80),.010,'rope',ms,bone,4)
    return (x,0,base)

def banner(ms,x,z,c,bone):
    pts=[(x,0,z),(x-.25,.02,z+.01),(x-.46,.09,z-.10),(x-.25,.05,z-.17),(x,0,z-.14)]
    mesh("Signal flag",pts,[(0,1,3,4),(1,2,3)],[c,'cream'],ms,bone,True)

def features(ms,L,B,D,style):
    if style == 4:
        # Single low wicker shelter and lashed cargo, most of the working deck open.
        box("Low rear wicker canopy", -.59, 0, D+.31, .44, .45, .08, 'mat', ms)
        for x in (-.78,-.39):
            for y in (-.18,.18):
                pole("Wicker awning support",(x,y,D),(x,y,D+.28),.020,'oar',ms)
        for x,y in ((-.22,-.10),(.08,.1),(.31,-.08)):
            box("Coasting cargo hamper",x,y,D+.10,.17,.20,.15,'crate',ms)
        pole("Long steering sweep",(-.78,0,D+.14),(-1.23,.29,.03),.022,'oar',ms)
    elif style == 5:
        # Clear working deck, two small lookouts, covered midships and a blue rail.
        for x,w in ((-.86,.63),(.76,.45)):
            box("Raised lookout deck",x,0,D+.14,w,.48,.22,'guard2',ms)
            for y in (-.23,.23):
                box("Lookout rail",x,y,D+.30,w,.04,.10,'indigo',ms)
        for y in (-.14,.14):
            box("Central deck housing",-.20,y,D+.16,.36,.21,.17,'dark',ms)
        pole("Forward pennant staff",(.90,0,D+.18),(.90,0,D+.70),.02,'oar',ms)
        banner(ms,.90,D+.70,'indigo',0)
    else:
        # Oversized covered hold, raised stern house and a lower open foredeck.
        box("Stern deck beam", -1.06,0,D+.19,.73,.91,.24,'hull2',ms)
        box("Square stern house", -1.02,0,D+.42,.61,.61,.32,'dark',ms)
        box("Red stern roof", -1.03,0,D+.64,.74,.76,.15,'red',ms)
        for x in (-.65,-.18,.29):
            box("Broad cargo hatch", x,0,D+.16,.39,.69,.21,'plank',ms)
            for y in (-.24,.24):
                pole("Hatch crosspiece", (x-.17,y,D+.27),(x+.17,y,D+.27),.018,'rope',ms)
        for x,y in ((.58,-.19),(.74,.20),(.90,-.12)):
            pole("Bundled trade cargo",(x,y,D+.03),(x+.06,y,D+.32),.105,'sack',ms,facets=6,r_end=.076)
def quat(rx,ry,rz):
    q=Quaternion((1,0,0),rx)@Quaternion((0,1,0),ry)@Quaternion((0,0,1),rz);return [q.x,q.y,q.z,q.w]
def body_keys(style):
    ranges=[(0,1800),(2000,3200),(3400,4150),(4400,6200)]
    angles=[((0,0,0),(.029,0,0),(0,0,0),(-.029,0,0),(0,0,0)),
            ((0,-.009,0),(.044,.012,0),(0,-.009,0),(-.044,.012,0),(0,-.009,0)),
            ((0,0,0),(.016,.023,0),(-.036,-.025,0),(0,-.005,0),(0,0,0)),
            ((0,0,0),(.13,-.14,0),(.28,-.25,0),(.41,-.41,0),(.65,-.50,0))]
    keys=[]; trans=[]
    for j,(lo,hi) in enumerate(ranges):
        for q,(ax,ay,az) in enumerate(angles[j]):
            t=lo+int((hi-lo)*q/4)
            keys.append([t,*quat(ax,ay,az)])
            z=[0,1.5,2.2,1.4,0][q]*(.65 if style==4 else 1) if j!=3 else -77*(q/4)**2
            trans.append([t,0,0,z])
    return keys,trans
def make_model(slug,title,L,B,D,style,ms):
    global parts
    parts=[]; hull(ms,L,B,D,style); features(ms,L,B,D,style)
    if style == 4:
        pivots = [rig(ms,.20,D,1.18,-.94,-.52,.13,style,1,.11,('cream','cream2'))]
        banner(ms,.34,D+1.31,'sea_green',1)
    elif style == 5:
        pivots = [rig(ms,-.24,D,1.51,-1.03,-.48,.18,style,1,.08,('cream','cream2')),
                  rig(ms,.58,D,.87,-.57,-.34,.13,style,2,.11,('rust','rust2'))]
    else:
        pivots = [rig(ms,-.67,D+.22,1.19,-.78,-.42,.11,style,1,.07,('rust','rust2')),
                  rig(ms,.15,D,1.70,-1.02,-.50,.15,style,2,.10,('cream','cream2')),
                  rig(ms,.88,D,1.13,-.72,-.43,.11,style,3,.09,('rust','rust2'))]
        banner(ms,.30,D+1.78,'red',2)
    seq=[dict(name='Stand',start=0,end=1800),dict(name='Walk',start=2000,end=3200,speed=270 if style==4 else 200),
         dict(name='Attack',start=3400,end=4150,non_looping=True),dict(name='Death',start=4400,end=6200,non_looping=True)]
    key,ts=body_keys(style)
    unit=48
    bones=[dict(name="Hull_Roll",parent=-1,pivot=[0,0,0],rotation=key,translation=ts)]
    for j,v in enumerate(pivots):
        keys=[]
        for k,s in enumerate(seq):
            a,b=s['start'],s['end']
            for fr,sway in ((a,0),((a+b)//2,.076 if k<3 else 0),(b,0)):
                keys.append([fr,*quat(sway,0,-sway*.75)])
        bones.append(dict(name='Mast_Bend_'+str(j+1),parent=0,pivot=[q*unit for q in v],rotation=keys))
    attach=[
      dict(name=name,parent=0,pivot=[x*unit,y*unit,z*unit])
      for name,(x,y,z) in [('Origin Ref',(0,0,0)),('Chest Ref',(0,0,D+.27)),('Overhead Ref',(0,0,D+1.8)),
                           ('Weapon Ref',(L*.78,0,D+.42)),('Sprite First Ref',(L*.64,B*.55,D+.40)),
                           ('Sprite Second Ref',(-L*.67,-B*.55,D+.39))]]
    group=[dict(vertices=[],normals=[],uv=[],triangles=[],bones=[],two_sided=False),
           dict(vertices=[],normals=[],uv=[],triangles=[],bones=[],two_sided=True)]
    for o,bone,two in parts:
        g=group[int(two)]; m=o.data; m.calc_loop_triangles()
        uv=m.uv_layers.active.data
        for t in m.loop_triangles:
            first=len(g['vertices']);g['triangles'].append([first,first+1,first+2])
            g['normals'].extend([tuple(t.normal)]*3);g['bones'].extend([bone]*3)
            for j,k in zip(t.vertices,t.loops):
                g['vertices'].append([p*unit for p in m.vertices[j].co])
                u,v=uv[k].uv;g['uv'].append((u,1-v))
    data=dict(name=title,texture="war3mapImported\\HarborTrials\\"+slug+".blp",sequences=seq,bones=bones,attachments=attach,geosets=group,animation_padding=100)
    (out/(slug+'.json')).write_text(json.dumps(data,separators=(',',':'))+'\n')
    (out/(slug+'.ppm')).write_bytes(b'P6\n64 64\n255\n'+ppm)
    return sum(len(g['triangles']) for g in group)

def light_and_render(slug,ms,L,D):
    scene=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-D*.26))
    bpy.context.object.name='Preview only: harbor water'; bpy.context.object.data.materials.append(ms['water'])
    scene.world=bpy.data.worlds.new("Harbor overcast"); scene.world.color=(.27,.27,.27)
    for name,loc,power,size in [('Key',(-2,-3,6),540,4),('Fill',(3,4,5),240,5)]:
        d=bpy.data.lights.new(name,'AREA'); l=bpy.data.objects.new(name,d); scene.collection.objects.link(l)
        l.location=loc;l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler();d.energy=power;d.shape='DISK';d.size=size
    d=bpy.data.cameras.new('In-game proof camera');c=bpy.data.objects.new(d.name,d);scene.collection.objects.link(c)
    d.type='ORTHO';d.ortho_scale=3.94;scene.camera=c
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=18;scene.cycles.use_denoising=False
    scene.render.resolution_x=448;scene.render.resolution_y=448;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='Standard';scene.render.image_settings.file_format='PNG'
    for tag,x,y,z in [('bow',4,-5,7.5),('stern',-4,-5,7.5),('top',.05,-.05,9)]:
        c.location=(x,y,z);c.rotation_euler=(Vector((0,0,D*.9))-c.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(out/(slug+'-'+tag+'.png')); bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(slug+'.blend')),compress=True)

for slug,title,L,B,D,style in assets:
    ms=setting(); triangles=make_model(slug,title,L,B,D,style,ms)
    print(f"{slug}: {triangles} triangles",flush=True)
    if '--preview' in sys.argv:
        light_and_render(slug,ms,L,D)
