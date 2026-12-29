"""Blockout da clareira de O Toque (roteiro v2).

Gera, em escala real (metros):
- terreno, 4 variantes de arvore, 5 pedras, 3 raizes, folha, poca;
- proxies do viajante, mochila, luva, criatura e mao da criatura;
- 15 cameras com os marcadores de tempo dos 17 planos (24 fps);
- animatic simples: viajante andando, sentando e levantando, mochila caindo,
  chao virando espelho (rugosidade) e criatura visivel so em reflexos (Cycles).

Saidas:
- blender/source/L_Clearing_Blockout.blend
- blender/export/blockout/<Asset>.fbx (cada malha na origem)
- blender/export/blockout/layout_clearing.json (posicoes para a Unreal)
- docs/asset_registry.csv atualizado (tris_actual, status=blockout)

Rodar:
    blender --background --python blender/scenes/blockout_clearing.py
ou, com o modulo bpy do PyPI:
    python blender/scenes/blockout_clearing.py
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import otq  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

SEED = 7
SCRIPT = "blender/scenes/blockout_clearing.py"
rnd = random.Random(SEED)

# ------------------------------------------------------------------ marcos do roteiro
SHOTS = [  # (inicio s, nome)
    (0, "S01_Copa"), (5, "S02_Veios"), (9, "S03_Clareira"), (13, "S04_Luva"),
    (16, "S05_PedraResponde"), (19, "S06_Contato"), (21, "S07_Transformacao"),
    (28, "S08_OutraMao"), (32, "S09_EleSente"), (35, "S10_Preso"), (37, "S11_Queda"),
    (39, "S12_MundoVolta"), (42, "S13_Marca"), (45, "S14_Caminho"), (48, "S15_Escolha"),
    (51, "S16_Titulo"), (55, "S17_PosTitulo"),
]
END_S = 57

STONE = Vector((0, 0, 0))
T_TOUCH = Vector((0, -0.95, 0))       # viajante tocando a pedra (olha para +Y)
T_SIT = Vector((0, -1.95, 0))         # onde ele cai sentado
PATH_DIR = Vector((0.45, 1.0, 0)).normalized()   # direcao do caminho de pedras
PATH_PERP = Vector((PATH_DIR.y, -PATH_DIR.x, 0))
STONE_DISTS = [16, 30, 46, 64]


def path_x(y):
    """Trilha de chegada, vindo do sul (-Y)."""
    return 1.4 * math.sin(y * 0.09)


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def ground_h(x, y):
    r = math.hypot(x, y)
    base = 0.35 * math.sin(x * 0.11) + 0.3 * math.cos(y * 0.09) + 0.15 * math.sin((x + y) * 0.23)
    return base * smoothstep(7, 18, r)


def on_ground(v):
    return Vector((v.x, v.y, ground_h(v.x, v.y)))


def facing(d):
    """rot_z para um proxy modelado olhando +Y passar a olhar na direcao d."""
    return math.atan2(-d.x, d.y)


# ------------------------------------------------------------------ cena
scene = otq.reset_scene()
scene.frame_start = 0
scene.frame_end = otq.sec(END_S)

C_ENV = otq.collection("Environment")
C_TREES = otq.collection("Trees", C_ENV)
C_ROCKS = otq.collection("Rocks", C_ENV)
C_ROOTS = otq.collection("Roots", C_ENV)
C_FOLIAGE = otq.collection("Foliage", C_ENV)
C_CHAR = otq.collection("Characters")
C_PROPS = otq.collection("Props")
C_REFL = otq.collection("ReflectionOnly")   # criatura: so aparece em reflexos
C_CAMS = otq.collection("Cameras")
C_LIGHT = otq.collection("Lights")

M_BARK = otq.material("M_Blk_Bark", (0.09, 0.06, 0.045), 0.9)
M_CANOPY = otq.material("M_Blk_Canopy", (0.03, 0.06, 0.035), 0.9)
M_GROUND = otq.material("M_Blk_Ground", (0.05, 0.045, 0.035), 0.9)
M_STONE = otq.material("M_Blk_Stone", (0.12, 0.13, 0.15), 0.6, (0.15, 0.45, 1.0), 0.7)
M_ROOT = otq.material("M_Blk_Root", (0.06, 0.07, 0.04), 0.9, (0.15, 0.45, 1.0), 0.06)
M_CHAR = otq.material("M_Blk_Char", (0.18, 0.17, 0.16), 0.8)
M_PROP = otq.material("M_Blk_Prop", (0.25, 0.18, 0.1), 0.8)
M_CREATURE = otq.material("M_Blk_Creature", (0.3, 0.3, 0.33), 0.7, (0.6, 0.65, 0.8), 0.5)  # marcador: emissao so na previa
M_LEAF = otq.material("M_Blk_Leaf", (0.25, 0.15, 0.05), 0.8)
M_PUDDLE = otq.material("M_Blk_Puddle", (0.01, 0.01, 0.015), 0.0)
M_LEAF.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1.0

meshes = {}   # nome do asset -> mesh
placed = []   # objetos posicionados (layout)


def add_mesh(name, bm, mat):
    me = otq.bm_to_mesh(bm, name)
    otq.assign(me, mat)
    meshes[name] = me
    return me


def put(asset, idx, col, loc, rot_z=0.0, scale=1.0):
    ob = otq.place(meshes[asset], f"{asset}_{idx:03d}", col, loc, rot_z, scale)
    placed.append(ob)
    return ob


# ------------------------------------------------------------------ terreno
bm = otq.new_bm()
import bmesh  # noqa: E402
res = bmesh.ops.create_grid(bm, x_segments=100, y_segments=100, size=80, calc_uvs=True)
for v in res["verts"]:
    v.co.z = ground_h(v.co.x, v.co.y)
add_mesh("Ground_Forest_01", bm, M_GROUND)
put("Ground_Forest_01", 1, C_ENV, (0, 0, 0))

# ------------------------------------------------------------------ arvores (4 variantes)
TREE_SPECS = [  # altura, raio do tronco, inclinacao
    (12.0, 0.38, 0.04), (14.5, 0.45, -0.03), (10.0, 0.30, 0.06), (16.0, 0.55, 0.0),
]
for i, (h, r, lean) in enumerate(TREE_SPECS, start=1):
    bm = otq.new_bm()
    lean_m = Matrix.Rotation(lean, 4, "X")
    otq.bm_cylinder(bm, r * 1.6, r * 0.55, h * 0.75, segs=14, mat=lean_m)  # tronco (base larga)
    for k in range(4):  # galhos principais
        a = k * math.pi / 2 + i
        z0 = h * (0.45 + 0.08 * k)
        p0 = lean_m @ Vector((0, 0, z0))
        p1 = p0 + Vector((math.cos(a) * h * 0.22, math.sin(a) * h * 0.22, h * 0.15))
        p2 = p1 + Vector((math.cos(a) * h * 0.08, math.sin(a) * h * 0.08, h * 0.12))
        otq.bm_tube(bm, [p0, p1, p2], r * 0.35, segs=6, taper=0.3)
    for k in range(3):  # massas de copa
        a = k * 2.1 + i
        c = lean_m @ Vector((math.cos(a) * h * 0.12, math.sin(a) * h * 0.12, h * (0.78 + 0.07 * k)))
        otq.bm_ico(bm, h * 0.16, 2, (1.0, 0.9, 0.75), Matrix.Translation(c))
    me = otq.bm_to_mesh(bm, f"Tree_Oak_{i:02d}")
    # copa com material proprio (slot 1) para a prevista ficar legivel
    me.materials.append(M_BARK)
    me.materials.append(M_CANOPY)
    for p in me.polygons:
        p.material_index = 1 if p.center.z > h * 0.62 and len(p.vertices) == 3 else 0
    meshes[me.name] = me


def dist_to_path(x, y):
    if y > -4:
        return 99.0
    return abs(x - path_x(y))


def dist_to_stone_line(p):
    rel = p - T_SIT
    t = rel.dot(PATH_DIR)
    if t < 0:
        return 99.0
    return (rel - PATH_DIR * t).length


trees = []
tries = 0
while len(trees) < 320 and tries < 30000:
    tries += 1
    p = Vector((rnd.uniform(-75, 75), rnd.uniform(-75, 75), 0))
    rr = p.length
    if rr < 6.5 or rr > 78:
        continue
    if dist_to_path(p.x, p.y) < 2.0 or dist_to_stone_line(p) < 1.8:
        continue
    if any((p - q).length < 3.4 for q in trees):
        continue
    trees.append(p)
for n, p in enumerate(trees, start=1):
    put(f"Tree_Oak_{rnd.randint(1, 4):02d}", n, C_TREES, on_ground(p) - Vector((0, 0, 0.1)),
        rnd.uniform(0, 2 * math.pi), rnd.uniform(0.85, 1.15))

# ------------------------------------------------------------------ pedras
bm = otq.new_bm()
otq.bm_ico(bm, 0.5, 3, (1.1, 0.85, 1.0), Matrix.Translation((0, 0, 0.45)))
add_mesh("Rock_Glow_01", bm, M_STONE)
put("Rock_Glow_01", 1, C_ROCKS, (0, 0, -0.05))

for i, d in enumerate(STONE_DISTS, start=2):
    bm = otq.new_bm()
    otq.bm_ico(bm, 0.45, 2, (1.0 + 0.1 * i % 3, 0.8, 0.9), Matrix.Translation((0, 0, 0.38)))
    add_mesh(f"Rock_Glow_{i:02d}", bm, M_STONE)
    p = T_SIT + PATH_DIR * d + PATH_PERP * rnd.uniform(-0.6, 0.6)
    put(f"Rock_Glow_{i:02d}", 1, C_ROCKS, on_ground(p) - Vector((0, 0, 0.05)), rnd.uniform(0, 6))

# ------------------------------------------------------------------ raizes
def root_points(length, wiggle, n=10, rise=0.06):
    pts = []
    for k in range(n):
        t = k / (n - 1)
        pts.append((t * length, math.sin(t * 5.0) * wiggle, rise * math.sin(t * math.pi) - 0.02))
    return pts


bm = otq.new_bm(); otq.bm_tube(bm, root_points(2.6, 0.15), 0.07, 8, 0.35); add_mesh("Root_Moss_01", bm, M_ROOT)
bm = otq.new_bm(); otq.bm_tube(bm, root_points(4.2, 0.25, 14), 0.09, 8, 0.3); add_mesh("Root_Moss_02", bm, M_ROOT)
bm = otq.new_bm(); otq.bm_tube(bm, root_points(1.8, 0.05, 8, 0.12), 0.06, 8, 0.5); add_mesh("Root_Moss_03", bm, M_ROOT)

# raizes com veios ao longo da trilha, apontando para a pedra (o "rastro")
n = 1
for y in range(-30, -6, 3):
    for side in (-1, 1):
        x = path_x(y) + side * rnd.uniform(0.5, 1.2)
        p = Vector((x, y, 0))
        to_stone = (STONE - p).normalized()
        rot = math.atan2(to_stone.y, to_stone.x)   # o tubo foi modelado ao longo de +X
        put(f"Root_Moss_{rnd.randint(1, 2):02d}", n, C_ROOTS, on_ground(p), rot + rnd.uniform(-0.3, 0.3))
        n += 1
# raizes saindo das arvores da borda em direcao a pedra
for k in range(8):
    a = k * 2 * math.pi / 8 + 0.2
    p = Vector((math.cos(a) * 6.0, math.sin(a) * 6.0, 0))
    put("Root_Moss_02", n, C_ROOTS, on_ground(p), a + math.pi + rnd.uniform(-0.2, 0.2))
    n += 1
# raiz do tropeco: cruza o caminho de recuo dele
put("Root_Moss_03", 1, C_ROOTS, (-0.9, -1.55, 0), 0.05)

# ------------------------------------------------------------------ folha
bm = otq.new_bm()
res = bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.05, calc_uvs=True)
add_mesh("Leaf_Oak_01", bm, M_LEAF)
for k in range(60):
    a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(1.0, 9.0)
    ob = put("Leaf_Oak_01", k + 1, C_FOLIAGE, (math.cos(a) * r, math.sin(a) * r, rnd.uniform(0.3, 6.0)), rnd.uniform(0, 6))
    ob.rotation_euler.x = rnd.uniform(-1.2, 1.2)

# ------------------------------------------------------------------ viajante (proxy; final = MetaHuman)
bm = otq.new_bm()
otq.bm_cylinder(bm, 0.42, 0.2, 1.48, segs=16)                                  # capa
otq.bm_cylinder(bm, 0.2, 0.17, 1.42, segs=12)                                  # corpo
otq.bm_ico(bm, 0.11, 2, (1, 1.1, 1.2), Matrix.Translation((0, 0.0, 1.62)))     # cabeca
otq.bm_ico(bm, 0.16, 2, (1, 1.1, 1.15), Matrix.Translation((0, -0.03, 1.64)))  # capuz
otq.bm_tube(bm, [(0.2, 0, 1.38), (0.24, 0.3, 1.15), (0.18, 0.55, 0.98)], 0.045, 8, 0.8)    # braco dir. estendido
otq.bm_tube(bm, [(-0.2, 0, 1.38), (-0.24, 0.05, 1.05), (-0.22, 0.12, 0.82)], 0.045, 8, 0.8)  # braco esq.
add_mesh("Char_Traveler_01", bm, M_CHAR)
trav = put("Char_Traveler_01", 1, C_CHAR, T_TOUCH)

bm = otq.new_bm(); otq.bm_box(bm, 0.32, 0.2, 0.45); add_mesh("Prop_Backpack_01", bm, M_PROP)
pack = put("Prop_Backpack_01", 1, C_PROPS, T_TOUCH + Vector((0, -0.25, 0.85)))

bm = otq.new_bm(); otq.bm_box(bm, 0.09, 0.03, 0.2); add_mesh("Prop_Glove_01", bm, M_PROP)
put("Prop_Glove_01", 1, C_PROPS, T_TOUCH + Vector((-0.24, 0.1, 0.78)))

bm = otq.new_bm()
bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=0.7, calc_uvs=True)
bm_verts = bm.verts[:]
otq.bm_transform(bm, bm_verts, Matrix.Diagonal((0.65, 0.85, 1, 1)))
add_mesh("Prop_Puddle_01", bm, M_PUDDLE)
CAM15 = T_SIT - PATH_DIR * 6.0                    # camera rente ao chao (cena 15)
puddle_p = CAM15 + PATH_DIR * 1.05                # poca logo a frente da lente
put("Prop_Puddle_01", 1, C_PROPS, puddle_p + Vector((0, 0, 0.01)), facing(PATH_DIR))

# ------------------------------------------------------------------ criatura (so em reflexos)
bm = otq.new_bm()
otq.bm_cylinder(bm, 0.05, 0.11, 2.15, segs=10)                                 # corpo longo
otq.bm_ico(bm, 0.12, 2, (0.8, 0.9, 1.6), Matrix.Translation((0, 0, 2.42)))     # cabeca sem rosto
for s in (-1, 1):
    otq.bm_tube(bm, [(s * 0.12, 0, 2.0), (s * 0.2, 0.05, 1.4), (s * 0.18, 0.1, 0.75)], 0.025, 6, 0.6)
add_mesh("Creature_Silhouette_01", bm, M_CREATURE)
creature = put("Creature_Silhouette_01", 1, C_REFL, T_TOUCH + Vector((0, -0.9, 0)))

bm = otq.new_bm()
otq.bm_box(bm, 0.07, 0.02, 0.09)
for k in range(4):
    x = -0.027 + k * 0.018
    otq.bm_tube(bm, [(x, 0, 0.09), (x * 1.2, 0.005, 0.2), (x * 1.3, 0.0, 0.31)], 0.006, 6, 0.6)
add_mesh("Creature_Hand_01", bm, M_CREATURE)
# mao do outro lado da pedra, dedos contra o ponto oposto ao toque dele
chand = put("Creature_Hand_01", 1, C_REFL, (0.16, -0.3, 1.02), math.pi)
chand.rotation_euler.x = math.radians(-110)

for ob in C_REFL.objects:   # Cycles: invisivel para a camera, visivel em reflexos
    ob.visible_camera = False
    ob.visible_shadow = False


# ------------------------------------------------------------------ animatic: viajante, mochila, criatura
def key(ob, t, loc, rot_z=None):
    ob.location = loc
    ob.keyframe_insert("location", frame=otq.sec(t))
    if rot_z is not None:
        ob.rotation_euler.z = rot_z
        ob.keyframe_insert("rotation_euler", frame=otq.sec(t))


def path_pt(y):
    return on_ground(Vector((path_x(y), y, 0)))


key(trav, 0, path_pt(-16), 0)
key(trav, 5, path_pt(-16), 0)
key(trav, 9, path_pt(-11.5), 0)
key(trav, 9.01, path_pt(-8.6), 0)
key(trav, 12.5, path_pt(-6.2), 0)
key(trav, 12.99, path_pt(-6.2), 0)
key(trav, 13, T_TOUCH, 0)
key(trav, 35, T_TOUCH, 0)
key(trav, 37, T_TOUCH + Vector((0, -0.35, 0)), 0)
key(trav, 38.2, T_SIT + Vector((0, 0, -0.8)), 0)              # "sentado" (proxy afundado)
key(trav, 47.5, T_SIT + Vector((0, 0, -0.8)), 0)
key(trav, 48.5, T_SIT, facing(PATH_DIR))                       # de pe, encarando o caminho

pack_on = Vector((0, -0.25, 0.85))
# mochila acompanha o viajante ate escapar do ombro
for t, base in [(5, path_pt(-16)), (9, path_pt(-11.5)), (9.01, path_pt(-8.6)), (12.5, path_pt(-6.2)),
                (12.99, path_pt(-6.2)), (13, T_TOUCH), (37.3, T_TOUCH + Vector((0, -0.3, 0)))]:
    key(pack, t, base + pack_on)
key(pack, 38.0, Vector((0.55, -1.6, 0.0)))
key(pack, 48.0, Vector((0.55, -1.6, 0.0)))
key(pack, 48.6, T_SIT + Vector((0, -0.25, 0.85)))

key(creature, 0, T_TOUCH + Vector((0, -0.9, 0)), 0)
key(creature, 47.9, T_TOUCH + Vector((0, -0.9, 0)), 0)
key(creature, 48, T_SIT + PATH_PERP * -0.9, facing(PATH_DIR))  # ao lado dele, so na poca

# chao vira espelho entre 0:20 e 0:27, volta entre 0:39 e 0:42 (TransformProgress)
rough = M_GROUND.node_tree.nodes["Principled BSDF"].inputs["Roughness"]
metal = M_GROUND.node_tree.nodes["Principled BSDF"].inputs["Metallic"]
for t, v in [(0, 0.9), (20, 0.9), (27, 0.02), (38.5, 0.02), (42, 0.9)]:
    rough.default_value = v
    rough.keyframe_insert("default_value", frame=otq.sec(t))
    metal.default_value = 1.0 if v < 0.5 else 0.0
    metal.keyframe_insert("default_value", frame=otq.sec(t))

# ------------------------------------------------------------------ cameras
CAM = {}


def cam(n, loc, target, lens):
    CAM[n] = otq.camera(f"Cam_Shot_{n:02d}", C_CAMS, loc, target, lens)
    return CAM[n]


f = otq.sec
c = cam(1, (-6, -26, 24), (0, -6, 1), 30)                                     # copa: descida
otq.key_cam(c, f(0), (1.0, -2.5, 30), (0, -14, 6))
otq.key_cam(c, f(5), (0.8, -4.0, 2.6), (0, -16, 0.4))
c = cam(2, (0, 0, 0), (0, 0, 0), 24)                                          # rente ao chao, acompanha
for t, y in [(5, -16), (9, -11.5)]:
    p = path_pt(y)
    otq.key_cam(c, f(t), p + Vector((0.7, 3.2, 0.18)), p + Vector((0.1, 0.4, 0.1)))
cam(3, (0.2, -11.5, 1.7), (0, 0, 0.9), 35)                                    # clareira, por tras
cam(4, (1.05, -0.65, 1.12), (0.18, -0.48, 0.98), 85)                          # luva, lateral
cam(5, (0.62, -1.85, 1.72), (0.05, -0.25, 0.8), 50)                              # por cima do ombro
cam(6, (0.55, -0.75, 1.05), (0.17, -0.4, 0.97), 100)                         # contato, close extremo
c = cam(7, (0, 0, 0), (0, 0, 0), 28)                                          # orbita 360
for k in range(9):
    t = 21 + 7 * k / 8
    a = -math.pi / 2 + 2 * math.pi * k / 8
    otq.key_cam(c, f(t), (math.cos(a) * 3.4, -0.6 + math.sin(a) * 3.4, 1.45), (0, -0.55, 1.1))
c = cam(8, (0, 0, 0), (0, 0, 0), 35)                                          # inclina para o espelho
otq.key_cam(c, f(28), (1.9, -1.5, 1.6), (0.1, -0.4, 1.0))
otq.key_cam(c, f(32), (1.9, -1.5, 1.6), (0.15, -0.4, -0.9))
cam(9, (0.7, 0.1, 1.6), (0, -0.9, 1.62), 85)                               # olhos
cam(10, (1.7, -1.1, 1.25), (0, -0.55, 1.0), 35)                               # preso
cam(11, (2.1, -2.6, 1.1), (0, -1.6, 0.55), 28)                                # queda
cam(12, (5.5, -7.5, 3.2), (0, -0.5, 0.8), 24)                                 # o mundo volta
cam(13, (0.4, -2.35, 1.2), (0.1, -1.6, 0.45), 50)                          # marca na palma
far = T_SIT + PATH_DIR * 40
cam(14, T_SIT + PATH_DIR * 0.4 + Vector((0, 0, 1.15)), (far.x, far.y, 0.9), 135)              # o caminho (POV)
tgt = T_SIT + PATH_DIR * 14
cam(15, (CAM15.x, CAM15.y, 0.18), (tgt.x, tgt.y, 0.55), 20)                          # a escolha, com a poca

for t, name in SHOTS:
    m = scene.timeline_markers.new(name, frame=otq.sec(t))
    num = int(name[1:3])
    if num in CAM:
        m.camera = CAM[num]
scene.camera = CAM[1]

# ------------------------------------------------------------------ luz (lua) e mundo
import bpy  # noqa: E402
ld = bpy.data.lights.new("Light_Moon_01", "SUN")
ld.energy = 0.25
ld.color = (0.6, 0.7, 1.0)
ld.angle = math.radians(1.0)
sun = bpy.data.objects.new("Light_Moon_01", ld)
sun.rotation_euler = (math.radians(55), 0, math.radians(30))
C_LIGHT.objects.link(sun)
world = bpy.data.worlds.new("World_Night_01")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.006, 0.014, 1)
scene.world = world

# ------------------------------------------------------------------ render da previa
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x = 960
scene.render.resolution_y = 402   # 2.39:1
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = 1.5

# ------------------------------------------------------------------ registro, export, save
otq.update_registry(list(meshes.keys()), "blockout", SCRIPT)

export_dir = otq.EXPORT / "blockout"
for name, me in meshes.items():
    tmp = bpy.data.objects.new(name, me)
    scene.collection.objects.link(tmp)
    otq.export_fbx([tmp], export_dir / f"{name}.fbx")
    bpy.data.objects.remove(tmp)
otq.write_layout([o for o in placed if o.name.split("_")[0] != "Leaf"], export_dir / "layout_clearing.json")
otq.write_animatic(scene, [(otq.sec(t), n) for t, n in SHOTS], otq.sec(END_S), CAM,
                   [trav, pack, creature], export_dir / "animatic_clearing.json")

otq.SOURCE.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(otq.SOURCE / "L_Clearing_Blockout.blend"))
print(f"OK: {len(meshes)} assets, {len(placed)} objetos, {len(trees)} arvores, {len(CAM)} cameras")
