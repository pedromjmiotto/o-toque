"""Funções comuns do projeto O Toque para scripts do Blender (bpy).

Regras que este módulo garante:
- 1 unidade = 1 metro (sistema métrico, unit scale 1.0), 24 fps.
- Nomes no formato Categoria_Nome[_Parte]_NN.
- Toda malha nasce com UV (gerada pelos operadores do bmesh).
- Transformações de forma são aplicadas na malha, não no objeto.
- Registro de triângulos em docs/asset_registry.csv.
"""

import csv
import json
import math
import re
from pathlib import Path

import bpy  # precisa vir antes de bmesh no modulo bpy do PyPI
import bmesh
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
REGISTRY = DOCS / "asset_registry.csv"
EXPORT = ROOT / "blender" / "export"
SOURCE = ROOT / "blender" / "source"

FPS = 24
# Categoria_Nome[_Parte...]_NN  (NN = 2 ou 3 digitos)
NAME_RE = re.compile(r"^[A-Z][A-Za-z]+(_[A-Za-z0-9]+)+_\d{2,3}$")


# ---------------------------------------------------------------- cena
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    s.unit_settings.scale_length = 1.0
    s.unit_settings.length_unit = "METERS"
    s.render.fps = FPS
    s.render.fps_base = 1.0
    return s


def collection(name, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(col)
    return col


def check_name(name):
    if not NAME_RE.match(name):
        raise ValueError(f"Nome fora do padrao Categoria_Nome_NN: {name!r}")
    return name


def sec(t):
    """Segundos -> frame."""
    return int(round(t * FPS))


# ---------------------------------------------------------------- malhas
def new_bm():
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")  # calc_uvs dos operadores precisa da camada pronta
    return bm


def bm_transform(bm, verts, mat):
    bmesh.ops.transform(bm, matrix=mat, verts=verts)


def bm_cylinder(bm, r1, r2, h, segs=12, mat=Matrix.Identity(4)):
    """Cilindro/cone com base em z=0."""
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1,
                                radius2=r2, depth=h, calc_uvs=True)
    bm_transform(bm, res["verts"], mat @ Matrix.Translation((0, 0, h / 2)))
    return res["verts"]


def bm_box(bm, sx, sy, sz, mat=Matrix.Identity(4)):
    """Caixa com base em z=0."""
    res = bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True)
    m = mat @ Matrix.Translation((0, 0, sz / 2)) @ Matrix.Diagonal((sx, sy, sz, 1))
    bm_transform(bm, res["verts"], m)
    return res["verts"]


def bm_ico(bm, radius, subdiv=2, scale=(1, 1, 1), mat=Matrix.Identity(4)):
    res = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius, calc_uvs=True)
    bm_transform(bm, res["verts"], mat @ Matrix.Diagonal((*scale, 1)))
    return res["verts"]


def bm_tube(bm, points, radius, segs=8, taper=1.0):
    """Tubo ao longo de uma polilinha (raizes). Raio afina ate radius*taper."""
    points = [Vector(p) for p in points]
    n = len(points)
    rings = []
    for i, p in enumerate(points):
        t = (points[min(i + 1, n - 1)] - points[max(i - 1, 0)]).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        a = t.cross(up).normalized()
        b = t.cross(a).normalized()
        r = radius * (1 + (taper - 1) * i / max(n - 1, 1))
        ring = [bm.verts.new(p + (a * math.cos(2 * math.pi * k / segs) + b * math.sin(2 * math.pi * k / segs)) * r)
                for k in range(segs)]
        rings.append(ring)
    for i in range(n - 1):
        for k in range(segs):
            k2 = (k + 1) % segs
            bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return [v for r in rings for v in r]


def ensure_uv(bm):
    """Garante uma camada UV (projecao simples para faces sem UV, ex.: tubos)."""
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        for loop in f.loops:
            if loop[uv].uv.length_squared == 0:
                co = loop.vert.co
                if abs(n.z) > max(abs(n.x), abs(n.y)):
                    loop[uv].uv = (co.x, co.y)
                elif abs(n.x) > abs(n.y):
                    loop[uv].uv = (co.y, co.z)
                else:
                    loop[uv].uv = (co.x, co.z)
    return uv


def bm_to_mesh(bm, name):
    check_name(name)
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:  # tampas de cilindro etc.: triangula para o FBX exportar tangentes
        bmesh.ops.triangulate(bm, faces=ngons)
    ensure_uv(bm)
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def place(mesh, obj_name, col, loc=(0, 0, 0), rot_z=0.0, scale=1.0):
    check_name(obj_name)
    ob = bpy.data.objects.new(obj_name, mesh)
    ob.location = loc
    ob.rotation_euler = (0, 0, rot_z)
    ob.scale = (scale, scale, scale)
    col.objects.link(ob)
    return ob


# ---------------------------------------------------------------- materiais
def material(name, color=(0.5, 0.5, 0.5), rough=0.8, emission=None, strength=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = strength
    return m


def assign(mesh, mat):
    mesh.materials.clear()
    mesh.materials.append(mat)


# ---------------------------------------------------------------- camera
def look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(name, col, loc, target, lens=35.0, sensor=36.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = sensor
    ob = bpy.data.objects.new(name, cd)
    col.objects.link(ob)
    ob.location = loc
    look_at(ob, target)
    return ob


def key_cam(ob, frame, loc, target):
    ob.location = loc
    look_at(ob, target)
    ob.keyframe_insert("location", frame=frame)
    ob.keyframe_insert("rotation_euler", frame=frame)


# ---------------------------------------------------------------- medicao
def tri_count(mesh):
    return sum(len(p.vertices) - 2 for p in mesh.polygons)


def read_registry():
    with open(REGISTRY, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_registry(rows):
    with open(REGISTRY, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def update_registry(mesh_names, status, script):
    rows = read_registry()
    by_name = {r["name"]: r for r in rows}
    for n in mesh_names:
        me = bpy.data.meshes[n]
        if n not in by_name:
            raise KeyError(f"{n} nao esta em asset_registry.csv: registre antes de criar")
        r = by_name[n]
        r["tris_actual"] = str(tri_count(me))
        r["status"] = status
        r["script"] = script
    write_registry(rows)


# ---------------------------------------------------------------- export
def export_fbx(objs, path):
    """FBX para Unreal: 1 m no Blender = 100 cm na Unreal (FBX_SCALE_UNITS)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(
        filepath=str(path), use_selection=True, apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Y", axis_up="Z",
        object_types={"MESH"}, mesh_smooth_type="FACE", use_tspace=True,
        add_leaf_bones=False, bake_anim=False, use_mesh_modifiers=True)


def write_layout(objs, path):
    """Posicoes dos objetos para a Unreal montar a cena (metros, graus)."""
    data = []
    for o in objs:
        data.append({
            "object": o.name,
            "asset": o.data.name,
            "collection": o.users_collection[0].name,
            "location_m": [round(v, 4) for v in o.location],
            "rotation_deg": [round(math.degrees(v), 3) for v in o.rotation_euler],
            "scale": [round(v, 4) for v in o.scale],
        })
    Path(path).write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")


def drop_holds(keys):
    """Remove amostras paradas no meio de um trecho sem movimento (mantem as pontas)."""
    out = []
    for i, k in enumerate(keys):
        same = lambda a, b: {x: v for x, v in a.items() if x != "frame"} == {x: v for x, v in b.items() if x != "frame"}
        if 0 < i < len(keys) - 1 and same(k, keys[i - 1]) and same(k, keys[i + 1]):
            continue
        out.append(k)
    return out


def write_animatic(scene, shots, end_frame, cams, objs, path):
    """Planos, cameras e objetos animados, amostrados a cada frame, para a Unreal (metros, graus).

    shots: [(frame_inicio, nome)]; cams: {numero_do_plano: camera}; objs: objetos animados.
    Camera: forward = -Z local e up = +Y local, em coordenadas do Blender.
    """
    starts = [s for s, _ in shots] + [end_frame]
    out_shots, out_cams = [], []
    for i, (start, name) in enumerate(shots):
        num = int(name[1:3])
        cam_ob = cams.get(num)
        out_shots.append({"name": name, "start_frame": start, "end_frame": starts[i + 1],
                          "camera": cam_ob.name if cam_ob else None})
        if cam_ob is None:
            continue
        frames = range(start, starts[i + 1]) if cam_ob.animation_data else [start]
        keys = []
        for fr in frames:
            scene.frame_set(fr)
            m = cam_ob.matrix_world.to_3x3()
            keys.append({"frame": fr,
                         "location_m": [round(v, 4) for v in cam_ob.matrix_world.translation],
                         "forward": [round(v, 5) for v in (m @ Vector((0, 0, -1))).normalized()],
                         "up": [round(v, 5) for v in (m @ Vector((0, 1, 0))).normalized()]})
        out_cams.append({"name": cam_ob.name, "shot": name, "lens_mm": cam_ob.data.lens,
                         "sensor_mm": cam_ob.data.sensor_width, "keys": drop_holds(keys)})
    out_objs = []
    for ob in objs:
        keys = []
        for fr in range(0, end_frame + 1):
            scene.frame_set(fr)
            keys.append({"frame": fr,
                         "location_m": [round(v, 4) for v in ob.location],
                         "rotation_deg": [round(math.degrees(v), 3) for v in ob.rotation_euler]})
        out_objs.append({"object": ob.name, "keys": drop_holds(keys)})
    scene.frame_set(0)
    data = {"fps": FPS, "end_frame": end_frame, "shots": out_shots, "cameras": out_cams, "objects": out_objs}
    Path(path).write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
