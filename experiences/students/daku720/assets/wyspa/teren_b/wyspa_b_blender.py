# Plan B: teren wyspy z A.N.T. Landscape.
# Uzycie: blender -b --python wyspa_b.py -- <katalog_presetow> <wyjscie.js> <wyjscie.glb> <podglad.png> <tekstura_piasku.jpg>
import bpy, sys, math, json, types
import numpy as np

a = sys.argv[sys.argv.index('--') + 1:]
PRESETY, OUT_JS, OUT_GLB, OUT_PNG, PIASEK = a
N, ROZ, R = 221, 110.0, 33.0          # siatka jak w grze: 110 x 110 m, co 0,5 m; promien wyspy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='bl_ext.user_default.antlandscape')

def pole(preset, seed, **zmiany):
    op = types.SimpleNamespace()
    exec(open(f'{PRESETY}/{preset}.py').read().replace('bpy.context.active_operator', 'OP'), {'bpy': bpy, 'OP': op})
    p = vars(op)
    p.update(dict(subdivision_x=N, subdivision_y=N, mesh_size=2.0, mesh_size_x=2.0, mesh_size_y=2.0, random_seed=seed,
                  edge_falloff='0', water_plane=False, refresh=True, auto_refresh=False, at_cursor=False, sphere_mesh=False,
                  tri_face=False, remove_double=False, ant_terrain_name=preset, land_material='', water_material='', vert_group=''))
    p.update(zmiany)
    for k in ('show_main_settings', 'show_noise_settings', 'show_displace_settings'): p.pop(k, None)
    bpy.ops.mesh.landscape_add(**p)
    ob = bpy.context.active_object
    H = np.zeros((N, N))
    for v in ob.data.vertices:
        i = round((v.co.x + 1) / 2 * (N - 1)); j = round((-v.co.y + 1) / 2 * (N - 1))
        H[j, i] = v.co.z
    bpy.data.objects.remove(ob)
    lo, hi = np.percentile(H, 1), np.percentile(H, 99)
    return np.clip((H - lo) / (hi - lo + 1e-9), 0, 1)   # 0..1

wzgorza = pole('cauliflower_hills', 7)
wydmy = pole('dunes', 13) * 2 - 1
brzeg = pole('another_noise', 21, noise_size=1.6) * 2 - 1

xs = np.linspace(-ROZ / 2, ROZ / 2, N)
X, Z = np.meshgrid(xs, xs)            # wiersz j = z, kolumna i = x (wspolrzedne gry)
def smooth(a0, b0, x): t = np.clip((x - a0) / (b0 - a0), 0, 1); return t * t * (3 - 2 * t)
def kat_roznica(a1, a2): return np.abs(np.angle(np.exp(1j * (a1 - a2))))

KAT = np.arctan2(Z, X)
# Miejsca, ktore musza zostac jak w planie A (kopce, start, skrzynia z tytulu, szczatki, pomost): tam bez wzgorz i bez poszarpania brzegu.
SPEC = [(7, -9, 3.5), (-10, -3, 3.5), (4, 10, 3.5), (0, 5.5, 4), (-7, 26, 4), (-26.5, -8.5, 5)]
STATEK = (-48, -62); KAT_POMOSTU = math.atan2(STATEK[1], STATEK[0]) + .28
tlum_brzeg = np.ones_like(X)
for kat in (KAT_POMOSTU, math.atan2(-8.5, -26.5), math.atan2(26, -7)):
    tlum_brzeg *= 1 - np.exp(-(kat_roznica(KAT, kat) / .22) ** 2)
d = np.hypot(X, Z) / R * (1 - .14 * brzeg * tlum_brzeg)
baza = 1.7 * (1 - smooth(.5, 1.05, d)) - 1.2 * smooth(.95, 1.4, d) - .15
srodek = 1 - smooth(.22, .72, d)
plaska = np.ones_like(X)
for sx, sz, r in SPEC: plaska *= 1 - np.exp(-((X - sx) ** 2 + (Z - sz) ** 2) / r ** 2)
H = baza + 3.4 * wzgorza ** 1.6 * srodek * plaska + .32 * wydmy * (1 - smooth(.6, .95, d)) * (.35 + .65 * plaska)

# Kontrola: kopce i start na ladzie
for sx, sz, _ in SPEC[:4]:
    i = int(round((sx + ROZ / 2) / ROZ * (N - 1))); j = int(round((sz + ROZ / 2) / ROZ * (N - 1)))
    print(f'KONTROLA ({sx},{sz}) wysokosc {H[j, i]:.2f}')
print(f'ZAKRES {H.min():.2f} .. {H.max():.2f} m, lad (>0.1 m): {(H > .1).mean() * ROZ * ROZ:.0f} m2')

cm = np.round(H * 100).astype(int)
with open(OUT_JS, 'w') as f:
    f.write('// Plan B: wysokosci terenu wyspy (cm) z A.N.T. Landscape, siatka 221 x 221 co 0,5 m, x i z od -55 do 55 m.\n')
    f.write('window.TEREN_B = {n: %d, rozmiar: %g, cm: %s};\n' % (N, ROZ, json.dumps(cm.flatten().tolist(), separators=(',', ':'))))

# Siatka do Vizarda (GLB) i podglad z gory
import bmesh
me = bpy.data.meshes.new('wyspa_b'); bm = bmesh.new()
vv = [[bm.verts.new((X[j, i], -Z[j, i], H[j, i])) for i in range(N)] for j in range(N)]
uv = bm.loops.layers.uv.new()
for j in range(N - 1):
    for i in range(N - 1):
        f = bm.faces.new((vv[j][i], vv[j + 1][i], vv[j + 1][i + 1], vv[j][i + 1]))
        for l in f.loops: l[uv].uv = (l.vert.co.x / 3, l.vert.co.y / 3)
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
ob = bpy.data.objects.new('wyspa_b', me); bpy.context.scene.collection.objects.link(ob)
mat = bpy.data.materials.new('piasek'); mat.use_nodes = True
tex = mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(PIASEK)
mat.node_tree.links.new(tex.outputs['Color'], mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
me.materials.append(mat)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', export_image_format='JPEG', export_yup=True, use_selection=False)

sc = bpy.context.scene
wo = bpy.data.objects.new('woda', bpy.data.meshes.new('woda')); sc.collection.objects.link(wo)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60); bm.to_mesh(wo.data); bm.free(); wo.location.z = .05
wm = bpy.data.materials.new('woda'); wm.use_nodes = True; wm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.05, .45, .55, 1)
wo.data.materials.append(wm)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (38, -52, 46); cam.rotation_euler = (math.radians(50), 0, math.radians(36))
s = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.data.energy = 4; s.rotation_euler = (.7, .3, .5); sc.collection.objects.link(s)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .75, .9, 1)
sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 900; sc.render.resolution_y = 600; sc.render.filepath = OUT_PNG
bpy.ops.render.render(write_still=True)
