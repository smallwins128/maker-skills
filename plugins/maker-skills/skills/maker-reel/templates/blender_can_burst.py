# Product still in Blender Cycles: a 250 mL slim can in its real shrink-sleeve art, on a wet studio sweep,
# in a seed bed with a frozen burst of seeds, juice and water caught mid-air (motion-blurred at ~1/1000 s).
# Brand-free: the label image comes in as an argument. Seeds are pomegranate arils; swap the aril block
# for other fruit. Colours and light are tuned for a red brand; retune for others.
# usage: <venv>/bin/python blender_can_burst.py <label_wrap.jpg> <absolute out.png> [scale% (use 50)] [samples]
#   setup: python3 -m venv bvenv && bvenv/bin/pip install bpy==5.2.3   (needs Python 3.13)
#   label: the full wrap width (visible panel + any strip that shows, not the glue overlap), cropped at 300 dpi
import bpy, bmesh, math, random, sys
from mathutils import Vector

LABEL, OUT = sys.argv[1], sys.argv[2]
SCALE = int(sys.argv[3]) if len(sys.argv) > 3 else 50
SAMPLES = int(sys.argv[4]) if len(sys.argv) > 4 else 64
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
cm = 0.01

def mat(name, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    for k, v in kw.items(): b.inputs[k].default_value = v
    return m, b

def obj_from_bm(name, bm, m=None, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if m: o.data.materials.append(m)
    return o

# ---------------- can ----------------
# Indian 250 mL slim can: the shrink sleeve covers the whole body, into the bottom curve and up the
# shoulder taper. Only the stand ring, rim and lid are bare metal. Profile in mm (r, z); r=25.6 mm so
# the 161 mm visible art wraps exactly once. Exact can dimensions are estimates.
mm = 0.001
R = 26.4*mm
metal, _ = mat('metal', **{'Base Color': (0.82, 0.83, 0.86, 1), 'Metallic': 1.0, 'Roughness': 0.18})
def lathe(name, prof, steps=128, m=metal):
    bm = bmesh.new()
    vs = [bm.verts.new((r*mm, 0, z*mm)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i+1])) for i in range(len(vs)-1)]
    bmesh.ops.spin(bm, geom=vs+es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2*math.pi, steps=steps, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, m)
lathe('can_bottom', [(0.01, 3.0), (19.0, 0.7), (21.5, 0), (23.2, 0.3), (24.6, 1.1)])
lathe('can_top', [(25.15, 130.2), (25.1, 131.6), (25.6, 132.3), (26.0, 133.1), (25.8, 133.9), (25.2, 134.0), (24.75, 133.4), (24.6, 132.2), (24.5, 131.5), (0.01, 131.5)])
TOP = 131.5*mm
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -4.5*mm, TOP + 0.5*mm))
tab = bpy.context.object; tab.scale = (11*mm, 21*mm, 0.6*mm); tab.data.materials.append(metal)
bv = tab.modifiers.new('bv', 'BEVEL'); bv.width = 0.3*mm; bv.segments = 3

# sleeve: lathe over the body profile with UVs; v runs along the profile's arc length
sleeve_prof = [(24.6, 1.1), (25.5, 1.7), (26.1, 2.6), (26.4, 3.8), (26.4, 125.5), (26.3, 126.6), (25.9, 128.0),
               (25.45, 129.2), (25.2, 129.9), (25.15, 130.2)]
img = bpy.data.images.load(LABEL)
lab, lb = mat('label', **{'Roughness': 0.38, 'Coat Weight': 0.45, 'Coat Roughness': 0.12})
nt = lab.node_tree; tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img; tex.extension = 'EXTEND'
nt.links.new(tex.outputs['Color'], lb.inputs['Base Color'])
seg = [0.0]
for (r0, z0), (r1, z1) in zip(sleeve_prof, sleeve_prof[1:]): seg.append(seg[-1] + math.hypot(r1-r0, z1-z0))
N = 256
bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
rings = [[bm.verts.new((r*mm*math.sin((i/N-0.5)*2*math.pi), -r*mm*math.cos((i/N-0.5)*2*math.pi), z*mm)) for i in range(N+1)]
         for r, z in sleeve_prof]
for j in range(len(rings)-1):
    v0, v1 = seg[j]/seg[-1], seg[j+1]/seg[-1]
    for i in range(N):
        f = bm.faces.new((rings[j][i], rings[j][i+1], rings[j+1][i+1], rings[j+1][i]))
        for l, uv in zip(f.loops, [(i/N, v0), ((i+1)/N, v0), ((i+1)/N, v1), (i/N, v1)]): l[uvl].uv = uv
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-8)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
label = obj_from_bm('label', bm, lab)
Y0, Y1 = 5*mm, 124*mm

# condensation: domed droplets in the sleeve's surface normal under a clear glossy coat, so the art
# shows through and only highlights change (refractive mesh drops sunk into the sleeve render black).
water, wb = mat('water', **{'Base Color': (1, 1, 1, 1), 'Roughness': 0.0, 'Transmission Weight': 1.0, 'IOR': 1.33})
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1, location=(0, 0, -1))
drop = bpy.context.object; drop.data.materials.append(water); bpy.ops.object.shade_smooth(); drop.hide_render = True
nt = lab.node_tree; L_ = nt.links.new
tc = nt.nodes.new('ShaderNodeTexCoord')
def drops(scale, rad, seed):
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = scale; vo.inputs['Randomness'].default_value = 1
    vo.voronoi_dimensions = '4D'; vo.inputs['W'].default_value = seed
    L_(tc.outputs['Object'], vo.inputs['Vector'])
    # dome height: sqrt(1 - (d/rad)^2), zero outside the drop; rad varies per cell via the cell colour
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0; mr.inputs['From Max'].default_value = 1
    mr.inputs['To Min'].default_value = rad*0.35; mr.inputs['To Max'].default_value = rad
    sep = nt.nodes.new('ShaderNodeSeparateColor'); L_(vo.outputs['Color'], sep.inputs['Color']); L_(sep.outputs['Red'], mr.inputs['Value'])
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; L_(vo.outputs['Distance'], dv.inputs[0]); L_(mr.outputs['Result'], dv.inputs[1])
    sq = nt.nodes.new('ShaderNodeMath'); sq.operation = 'MULTIPLY'; L_(dv.outputs['Value'], sq.inputs[0]); L_(dv.outputs['Value'], sq.inputs[1])
    om = nt.nodes.new('ShaderNodeMath'); om.operation = 'SUBTRACT'; om.inputs[0].default_value = 1; L_(sq.outputs['Value'], om.inputs[1])
    cl = nt.nodes.new('ShaderNodeMath'); cl.operation = 'MAXIMUM'; cl.inputs[1].default_value = 0; L_(om.outputs['Value'], cl.inputs[0])
    rt = nt.nodes.new('ShaderNodeMath'); rt.operation = 'SQRT'; L_(cl.outputs['Value'], rt.inputs[0])
    return rt
big, small = drops(260, 0.42, 1.3), drops(900, 0.38, 7.7)
mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L_(big.outputs['Value'], mx.inputs[0]); L_(small.outputs['Value'], mx.inputs[1])
bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.9; bump.inputs['Distance'].default_value = 0.0006
L_(mx.outputs['Value'], bump.inputs['Height']); L_(bump.outputs['Normal'], lb.inputs['Coat Normal'])
lb.inputs['Coat Weight'].default_value = 1.0; lb.inputs['Coat Roughness'].default_value = 0.02; lb.inputs['Coat IOR'].default_value = 1.33
# where there are drops the base layer is wetter too (slightly darker, glossier)
mr2 = nt.nodes.new('ShaderNodeMapRange'); mr2.inputs['From Min'].default_value = 0; mr2.inputs['From Max'].default_value = 0.05
mr2.inputs['To Min'].default_value = 0.42; mr2.inputs['To Max'].default_value = 0.12
L_(mx.outputs['Value'], mr2.inputs['Value']); L_(mr2.outputs['Result'], lb.inputs['Roughness'])

# ---------------- studio sweep ----------------
floor_m, fb = mat('floor', **{'Base Color': (0.30, 0.012, 0.02, 1), 'Roughness': 0.12, 'Coat Weight': 0.6, 'Coat Roughness': 0.03})
nt = floor_m.node_tree
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 18; nz.inputs['Detail'].default_value = 4
cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.45; cr.inputs['From Max'].default_value = 0.6
cr.inputs['To Min'].default_value = 0.03; cr.inputs['To Max'].default_value = 0.35
nt.links.new(nz.outputs['Fac'], cr.inputs['Value']); nt.links.new(cr.outputs['Result'], fb.inputs['Roughness'])
prof = [(-1.2, 0)] + [(0.35 + 0.4*math.sin(a), 0.4 - 0.4*math.cos(a)) for a in [i/24*math.pi/2 for i in range(25)]] + [(0.75, 1.6)]
bm = bmesh.new()
L = [bm.verts.new((-1.5, y, z)) for y, z in prof]; Rr = [bm.verts.new((1.5, y, z)) for y, z in prof]
for i in range(len(prof)-1): bm.faces.new((L[i], Rr[i], Rr[i+1], L[i+1]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
sweep = obj_from_bm('sweep', bm, floor_m)

# ---------------- seeds (arils) ----------------
aril_m, ab = mat('aril', **{'Base Color': (0.75, 0.0, 0.05, 1), 'Roughness': 0.05, 'Transmission Weight': 0.85, 'IOR': 1.36,
                            'Coat Weight': 0.0})
nt = aril_m.node_tree; va = nt.nodes.new('ShaderNodeVolumeAbsorption')
va.inputs['Color'].default_value = (0.95, 0.05, 0.12, 1); va.inputs['Density'].default_value = 120
nt.links.new(va.outputs['Volume'], nt.nodes['Material Output'].inputs['Volume'])
pip_m, _ = mat('pip', **{'Base Color': (0.92, 0.78, 0.72, 1), 'Roughness': 0.55, 'Subsurface Weight': 0.4})
variants = []
for k in range(6):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    jit = [(random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)) for _ in range(5)]
    for v in bm.verts:
        x, y, z = v.co; t = 1 - 0.38*max(0, z)                     # teardrop: narrower at the tip
        n = sum(a*x + b*y + c*z for a, b, c in jit) * 0.035         # soft facets from packing in the fruit
        v.co = Vector((x*t*0.33*cm*(1+n), y*t*0.30*cm*(1+n), z*0.48*cm*(1+n)))
    for f in bm.faces: f.material_index = 0
    me = bpy.data.meshes.new(f'aril{k}'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(aril_m)
    # inner pip as a second object joined in
    pm = bpy.data.meshes.new('pipm'); pb = bmesh.new(); bmesh.ops.create_icosphere(pb, subdivisions=2, radius=1)
    for v in pb.verts: v.co = Vector((v.co.x*0.11*cm, v.co.y*0.10*cm, v.co.z*0.24*cm - 0.08*cm))
    pb.to_mesh(pm); pb.free()
    a = bpy.data.objects.new('a', me); p = bpy.data.objects.new('p', pm); p.data.materials.append(pip_m)
    sc.collection.objects.link(a); sc.collection.objects.link(p)
    for p_ in pm.polygons: p_.use_smooth = True
    bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); a.select_set(True); bpy.context.view_layer.objects.active = a
    bpy.ops.object.join()
    a.hide_render = True; a.hide_viewport = True; a.location = (0, 0, -1)
    variants.append(a.data)

placed = []
def ok(x, y):
    if math.hypot(x, y) < R + 1.3*cm: return False
    return all((x-px)**2 + (y-py)**2 > (0.62*cm)**2 for px, py in placed)
tries = 0
while len(placed) < 950 and tries < 200000:
    tries += 1
    # denser in the foreground and around the can, sparser behind
    x = random.gauss(0, 7*cm); y = random.uniform(-26*cm, 12*cm)
    if y > 0 and random.random() < 0.55: continue
    if ok(x, y): placed.append((x, y))
for i, (x, y) in enumerate(placed):
    o = bpy.data.objects.new(f's{i}', random.choice(variants)); sc.collection.objects.link(o)
    o.rotation_euler = (math.pi/2 + random.uniform(-0.35, 0.35), random.uniform(-0.3, 0.3), random.uniform(0, 2*math.pi))
    s = random.uniform(0.85, 1.15); o.scale = (s, s, s)
    o.location = (x, y, 0.29*cm*s)
# a few drops of water on the floor too
for i in range(260):
    x, y = random.gauss(0, 8*cm), random.uniform(-24*cm, 8*cm)
    if math.hypot(x, y) < R + 0.2*cm: continue
    o = bpy.data.objects.new(f'w{i}', drop.data); sc.collection.objects.link(o)
    r = random.uniform(0.03, 0.18)*cm; o.scale = (r, r*random.uniform(0.8, 1.3), r*0.35); o.location = (x, y, 0)

# ---------------- frozen burst v2: the can has just landed in the seed bed ----------------
# Seeds leave the base at slightly different moments, thrown mostly to camera-left and back,
# keyed at frames 0 and 2 along their velocity so Cycles motion blur (frame 1) smears the fast ones.
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
sc.render.fps = 120                                   # a 1/240 s high-speed exposure with shutter 0.5
g = 9.81; rs = random.Random(21)
# broken halves: two variants bisected and capped
halves = []
for k in range(2):
    bm = bmesh.new(); bm.from_mesh(variants[k])
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, 0, 0.0005), plane_no=(0.3, 0.1, 1), clear_outer=True)
    edges = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    bmesh.ops.holes_fill(bm, edges=edges)
    me = bpy.data.meshes.new(f'half{k}'); bm.to_mesh(me); bm.free()
    me.materials.append(aril_m); me.materials.append(pip_m); halves.append(me)
pith_m, _ = mat('pith', **{'Base Color': (0.93, 0.86, 0.66, 1), 'Roughness': 0.6, 'Subsurface Weight': 0.3})
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
for v in bm.verts: v.co = Vector((v.co.x*2.2*mm*(1+0.3*math.sin(5*v.co.y)), v.co.y*1.4*mm, v.co.z*0.25*mm))
pith = bpy.data.meshes.new('pith'); bm.to_mesh(pith); bm.free(); pith.materials.append(pith_m)
juice = bpy.data.meshes.new('juice'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1); bm.to_mesh(juice); bm.free()
for p_ in juice.polygons: p_.use_smooth = True
juice.materials.append(aril_m)

def fly(name, mesh, scale, keep_logo=True, h_rng=(0.12, 0.62), v_rng=(0.35, 1.5), spin=30):
    while True:
        th = rs.gauss(-1.15, 0.85) if rs.random() < 0.6 else rs.uniform(-math.pi, math.pi)
        vh = rs.uniform(*h_rng); vz = rs.uniform(*v_rng) if rs.random() < 0.85 else rs.uniform(1.5, 1.9)
        t = rs.uniform(0.04, 0.16)                      # launched at different moments
        r = R + 0.004 + vh*t; z = vz*t - 0.5*g*t*t
        x, y = r*math.sin(th), -r*math.cos(th)
        if z < 0.003: continue
        if keep_logo and y < -0.012 and abs(x) < R - 0.002 and 0.028 < z < 0.128: continue
        break
    vx, vy, vzz = vh*math.sin(th), -vh*math.cos(th), vz - g*t
    o = bpy.data.objects.new(name, mesh); sc.collection.objects.link(o)
    o.scale = scale; rot = Vector((rs.uniform(0, 6.3), rs.uniform(0, 6.3), rs.uniform(0, 6.3)))
    w = Vector((rs.gauss(0, spin), rs.gauss(0, spin), rs.gauss(0, spin)))
    for f, dt in ((0, -1/120), (2, 1/120)):
        o.location = (x + vx*dt, y + vy*dt, z + vzz*dt); o.rotation_euler = rot + w*dt
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    return o
for i in range(470):
    s_ = rs.choice([rs.uniform(0.55, 0.8), rs.uniform(0.8, 1.15), rs.uniform(0.8, 1.15), rs.uniform(1.15, 1.35)])
    mesh = rs.choice(halves) if rs.random() < 0.12 else rs.choice(variants)
    fly(f'air{i}', mesh, (s_, s_, s_))
for i in range(160):                                   # juice droplets thrown with the seeds
    d = rs.uniform(0.3, 1.3)*mm; fly(f'juice{i}', juice, (d, d, d*rs.uniform(1.0, 1.8)), spin=0)
for i in range(22):                                    # flecks of pith
    fly(f'pith{i}', pith, (1, 1, 1), h_rng=(0.1, 0.4), v_rng=(0.3, 1.0))
for i in range(70):                                    # splash ring of water at the base
    th = rs.uniform(0, 2*math.pi); r = R + rs.uniform(0.002, 0.03); z = rs.uniform(0.001, 0.02)
    o = bpy.data.objects.new(f'ring{i}', drop.data); sc.collection.objects.link(o)
    d = rs.uniform(0.3, 1.1)*mm; o.scale = (d, d, d); o.location = (r*math.sin(th), -r*math.cos(th), z)
# water on the sleeve: clear + glossy by fresnel, no refraction (refractive drops on the sleeve go black)
wet = bpy.data.materials.new('wet'); wet.use_nodes = True; wn = wet.node_tree.nodes; wl = wet.node_tree.links
for n in list(wn):
    if n.type != 'OUTPUT_MATERIAL': wn.remove(n)
tr = wn.new('ShaderNodeBsdfTransparent'); gl = wn.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.02
fr = wn.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.6; mx_ = wn.new('ShaderNodeMixShader')
wl.new(fr.outputs[0], mx_.inputs[0]); wl.new(tr.outputs[0], mx_.inputs[1]); wl.new(gl.outputs[0], mx_.inputs[2])
wl.new(mx_.outputs[0], wn['Material Output'].inputs['Surface'])
dripme = drop.data.copy(); dripme.materials.clear(); dripme.materials.append(wet)
# drips running down the sleeve: drop heads with thin trails, sitting on (not sunk into) the surface
for k, (ph, z0, L) in enumerate([(-38, 0.104, 0.022), (-27, 0.072, 0.016), (31, 0.093, 0.026), (40, 0.052, 0.012), (-44, 0.040, 0.018)]):
    a_ = math.radians(ph)
    for j in range(14):
        f = j/13; zz = z0 - f*L; w = (0.35 + 0.95*f**3)*mm
        o = bpy.data.objects.new(f'drip{k}_{j}', dripme); sc.collection.objects.link(o)
        rr = R + 0.45*w*0.55
        o.location = (rr*math.sin(a_), -rr*math.cos(a_), zz); o.rotation_euler = (0, 0, a_)
        o.scale = (w, w*0.55, w*(1.6 if j < 13 else 1.15))

sc.frame_set(1)
# turn the can so the wordmark (texture u ~0.48 here) faces the camera; tune per label
pivot = bpy.data.objects.new('can_pivot', None); sc.collection.objects.link(pivot)
for n in ('can_bottom', 'can_top', 'label', 'Cube'):
    if n in bpy.data.objects: bpy.data.objects[n].parent = pivot
pivot.rotation_euler = (0, 0, math.radians(5.5))

# ---------------- light ----------------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.02, 0.002, 0.003, 1)
def area(name, loc, size, power, color=(1, 1, 1), shape='RECTANGLE', aim=(0, 0, 0.07)):
    d = bpy.data.lights.new(name, 'AREA'); d.shape = shape; d.size, d.size_y = size; d.energy = power; d.color = color
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
area('key', (-0.32, -0.38, 0.42), (0.45, 0.45), 5, (1, 0.96, 0.92))
area('rimL', (-0.22, 0.14, 0.14), (0.04, 0.5), 4)
area('rimR', (0.22, 0.16, 0.16), (0.04, 0.5), 4.5)
area('front_strip', (0.16, -0.45, 0.16), (0.03, 0.4), 1.2)
area('backdrop', (0, 0.3, 0.3), (0.6, 0.4), 2.5, (1, 0.55, 0.5), aim=(0, 0.75, 0.35))

# ---------------- camera ----------------
cd = bpy.data.cameras.new('cam'); cd.lens = 50; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0.03, -0.43, 0.055)
tgt = Vector((0, 0, 0.078)); cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
cd.dof.use_dof = True; cd.dof.focus_distance = (Vector((0, -R, 0.07)) - cam.location).length; cd.dof.aperture_fstop = 2.8

# ---------------- render ----------------
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = SCALE
c = sc.cycles; c.device = 'CPU'; c.samples = SAMPLES; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 16; c.transmission_bounces = 16; c.glossy_bounces = 6; c.caustics_reflective = False; c.caustics_refractive = False
c.blur_glossy = 1.0
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
r.use_motion_blur = True; r.motion_blur_shutter = 0.12; r.motion_blur_position = 'CENTER'
r.filepath = OUT; r.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
print('wrote', OUT)
