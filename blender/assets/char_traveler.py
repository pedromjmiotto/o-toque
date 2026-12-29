"""Char_Traveler_01: o viajante (capa com capuz, tunica, botas; mao direita nua, esquerda com luva).

Malha estatica na pose do toque: olha para +Y, pes em z=0, mao direita estendida ate a pedra.
Sem esqueleto. Usado pelo blockout_clearing.py via build().
"""

import math
import random

import otq
import bmesh
from mathutils import Matrix, Vector

NAME = "Char_Traveler_01"
CLOAK, TUNIC, LEATHER, SKIN = range(4)
FRONT = math.pi / 2   # angulo do +Y


def ring(bm, center, rx, ry, n=32, gap=0.0, wrinkle=None):
    """Anel eliptico. gap > 0 deixa uma abertura na frente (meia-largura em radianos)."""
    verts = []
    count = n + 1 if gap else n
    for k in range(count):
        a = FRONT + gap + (2 * math.pi - 2 * gap) * k / n
        f = 1.0 + (wrinkle(a) if wrinkle else 0.0)
        verts.append(bm.verts.new((center[0] + math.cos(a) * rx * f, center[1] + math.sin(a) * ry * f, center[2])))
    return verts


def loft(bm, rings, mat, closed=True, caps=(False, False)):
    faces = []
    for a, b in zip(rings, rings[1:]):
        n = len(a)
        for k in range(n if closed else n - 1):
            k2 = (k + 1) % n
            faces.append(bm.faces.new((a[k], a[k2], b[k2], b[k])))
    if caps[0]:
        faces.append(bm.faces.new(list(reversed(rings[0]))))
    if caps[1]:
        faces.append(bm.faces.new(rings[-1]))
    for f in faces:
        f.material_index = mat
    return faces


def limb(bm, points, radii, mat, segs=12):
    """Tubo com raio por ponto, fechado nas pontas."""
    pts = [Vector(p) for p in points]
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((0, 1, 0))
        a = t.cross(up).normalized()
        b = t.cross(a).normalized()
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / segs) + b * math.sin(2 * math.pi * k / segs)) * radii[i])
                      for k in range(segs)])
    loft(bm, rings, mat, caps=(True, True))


def hand(bm, wrist, forward, side, mat, curl=0.012):
    """Palma, quatro dedos e polegar. side aponta do mindinho para o polegar."""
    w, f = Vector(wrist), Vector(forward).normalized()
    s = (Vector(side) - f * Vector(side).dot(f)).normalized()
    down = f.cross(s).normalized()
    if down.z > 0:
        down = -down
    limb(bm, [w, w + f * 0.035, w + f * 0.085], [0.028, 0.038, 0.034], mat, 10)
    for i, length in enumerate((0.062, 0.078, 0.082, 0.07)):   # mindinho -> indicador
        base = w + f * 0.085 + s * (-0.027 + 0.018 * i)
        mid = base + f * length * 0.55 + down * curl * 0.4
        tip = base + f * length + down * curl
        limb(bm, [base, mid, tip], [0.0105, 0.0095, 0.0065], mat, 8)
    t0 = w + f * 0.02 + s * 0.028
    limb(bm, [t0, t0 + f * 0.04 + s * 0.022, t0 + f * 0.075 + s * 0.028 + down * curl], [0.015, 0.012, 0.008], mat, 8)


def box(bm, size, center, mat):
    for f in {f for v in otq.bm_box(bm, *size, Matrix.Translation((center[0], center[1], center[2] - size[2] / 2)))
              for f in v.link_faces}:
        f.material_index = mat


def shell(bm, faces, thickness):
    """Da espessura a um pano (capa, capuz)."""
    new = bmesh.ops.solidify(bm, geom=faces, thickness=thickness)["geom"]
    for f in new:
        if isinstance(f, bmesh.types.BMFace):
            f.material_index = CLOAK


def build(materials):
    """materials: lista na ordem CLOAK, TUNIC, LEATHER, SKIN. Devolve a malha."""
    rnd = random.Random(11)
    bm = otq.new_bm()

    # botas e pernas
    for s in (-1, 1):
        x = 0.1 * s
        boot = [ring(bm, (x, y, z), rx, ry, 16) for z, y, rx, ry in (
            (0.0, 0.045, 0.062, 0.135), (0.035, 0.045, 0.068, 0.14), (0.09, 0.025, 0.06, 0.11),
            (0.14, 0.0, 0.055, 0.07), (0.3, 0.0, 0.063, 0.068), (0.44, 0.0, 0.072, 0.078))]
        loft(bm, boot, LEATHER, caps=(True, True))
        loft(bm, [ring(bm, (x, 0, z), r, r * 1.08, 16) for z, r in ((0.41, 0.082), (0.45, 0.084))], LEATHER, caps=(True, True))
        limb(bm, [(x, 0, 0.43), (x * 0.98, 0.01, 0.68), (x * 0.9, 0, 0.95)], [0.064, 0.072, 0.092], TUNIC)

    # tunica
    pleat = lambda amp: (lambda a: amp * math.sin(a * 11))
    loft(bm, [ring(bm, (0, 0, z), rx, ry, 44, wrinkle=pleat(w)) for z, rx, ry, w in (
        (0.66, 0.225, 0.17, 0.06), (0.8, 0.195, 0.145, 0.04), (0.96, 0.152, 0.112, 0.0), (1.1, 0.165, 0.122, 0.0),
        (1.27, 0.19, 0.132, 0.0), (1.39, 0.205, 0.118, 0.0), (1.46, 0.13, 0.09, 0.0), (1.5, 0.062, 0.062, 0.0))],
         TUNIC, caps=(True, True))

    # cinto, fivela, bolsa e alca atravessada
    loft(bm, [ring(bm, (0, 0, z), 0.163, 0.123, 32) for z in (0.935, 0.99)], LEATHER, caps=(True, True))
    box(bm, (0.06, 0.02, 0.05), (0, 0.128, 0.962), LEATHER)
    box(bm, (0.09, 0.06, 0.11), (0.15, -0.02, 0.88), LEATHER)
    limb(bm, [(-0.17, 0.06, 1.41), (-0.06, 0.14, 1.27), (0.05, 0.14, 1.13), (0.15, 0.08, 0.98)], [0.016] * 4, LEATHER, 6)

    # pescoco e cabeca
    limb(bm, [(0, 0.005, 1.45), (0, 0.015, 1.56)], [0.052, 0.05], SKIN)
    head = [ring(bm, (0, y, z), rx, ry, 24) for z, y, rx, ry in (
        (1.53, 0.045, 0.03, 0.045), (1.56, 0.032, 0.06, 0.075), (1.61, 0.022, 0.076, 0.09), (1.66, 0.018, 0.082, 0.097),
        (1.71, 0.01, 0.084, 0.1), (1.755, 0.0, 0.068, 0.082), (1.775, 0.0, 0.03, 0.038))]
    loft(bm, head, SKIN, caps=(True, True))
    limb(bm, [(0, 0.11, 1.665), (0, 0.128, 1.62), (0, 0.108, 1.607)], [0.008, 0.014, 0.009], SKIN, 8)   # nariz

    # capuz fundo: aberto na frente, fechando no alto, com aba que avanca sobre o rosto
    hood_rings = [ring(bm, (0, y, z), rx, ry, 36, gap=math.radians(g)) for z, y, rx, ry, g in (
        (1.45, -0.01, 0.15, 0.15, 34), (1.53, 0.0, 0.128, 0.15, 48), (1.62, 0.005, 0.132, 0.165, 54),
        (1.71, 0.01, 0.135, 0.17, 50), (1.775, 0.005, 0.122, 0.16, 32), (1.82, -0.02, 0.085, 0.125, 12),
        (1.845, -0.05, 0.035, 0.06, 6))]
    for r, z in zip(hood_rings, (0, 0.02, 0.08, 0.13, 0.14, 0.09, 0.02)):   # aba avanca sobre o rosto
        for v in r:
            f = max(0.0, v.co.y / 0.17)
            v.co.y += z * f
            v.co.z -= z * 0.35 * f
    hood = loft(bm, hood_rings, CLOAK, closed=False)
    hood.append(bm.faces.new(hood_rings[-1]))
    hood[-1].material_index = CLOAK
    shell(bm, hood, 0.012)

    # capa: cai dos ombros com dobras que crescem ate a barra irregular
    cape_rings = []
    profile = ((1.475, -0.012, 0.135, 0.12, 40), (1.43, -0.018, 0.25, 0.155, 62), (1.3, -0.025, 0.285, 0.165, 70),
               (1.1, -0.035, 0.3, 0.19, 68), (0.85, -0.045, 0.32, 0.235, 62), (0.55, -0.055, 0.355, 0.29, 60),
               (0.28, -0.065, 0.39, 0.33, 62))
    for i, (z, y, rx, ry, g) in enumerate(profile):
        t = i / (len(profile) - 1)
        folds = lambda a, t=t: t * (0.09 * math.sin(a * 9) + 0.045 * math.sin(a * 17 + 1.3))
        r = ring(bm, (0, y, z), rx, ry, 72, gap=math.radians(g), wrinkle=folds)
        if i == len(profile) - 1:
            for v in r:
                v.co.z += rnd.uniform(-0.035, 0.03)
        cape_rings.append(r)
    shell(bm, loft(bm, cape_rings, CLOAK, closed=False), 0.009)
    for s in (-1, 1):   # fecho da capa
        box(bm, (0.035, 0.025, 0.035), (0.075 * s, 0.11, 1.435), LEATHER)

    # braco direito estendido ate a pedra, mao nua
    wrist = (0.183, 0.47, 1.018)
    limb(bm, [(0.175, 0.0, 1.385), (0.235, 0.13, 1.28), (0.25, 0.27, 1.17), (0.215, 0.38, 1.09), (0.19, 0.44, 1.037)],
         [0.07, 0.058, 0.05, 0.044, 0.04], TUNIC)
    limb(bm, [(0.197, 0.42, 1.053), (0.187, 0.455, 1.028)], [0.047, 0.047], LEATHER)   # punho
    hand(bm, wrist, (-0.08, 0.93, -0.3), (-1, 0, 0), SKIN)

    # braco esquerdo caido, com luva
    limb(bm, [(-0.175, 0.0, 1.385), (-0.235, 0.0, 1.24), (-0.25, 0.035, 1.1), (-0.238, 0.075, 0.97), (-0.228, 0.1, 0.9)],
         [0.07, 0.056, 0.05, 0.044, 0.04], TUNIC)
    limb(bm, [(-0.232, 0.088, 0.935), (-0.226, 0.105, 0.875)], [0.047, 0.043], LEATHER)
    hand(bm, (-0.226, 0.108, 0.87), (0.06, 0.2, -0.98), (0, 1, 0), LEATHER, curl=0.02)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = otq.bm_to_mesh(bm, NAME)
    for m in materials:
        me.materials.append(m)
    me.set_sharp_from_angle(angle=math.radians(50))
    return me
