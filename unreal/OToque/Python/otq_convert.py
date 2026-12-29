"""Conversao Blender -> Unreal, sem depender do modulo unreal (testavel fora do editor).

Blender: metros, Z para cima, mao direita. Unreal: centimetros, Z para cima, mao esquerda.
O importador de FBX da Unreal espelha o eixo Y, entao a cena inteira passa por (x, y, z) -> (x, -y, z).
Rodar `python otq_convert.py` executa o autoteste.
"""

import math


def loc(m):
    """Posicao em metros (Blender) -> centimetros (Unreal)."""
    return (m[0] * 100.0, -m[1] * 100.0, m[2] * 100.0)


def vec(v):
    """Direcao (Blender) -> direcao (Unreal)."""
    return (v[0], -v[1], v[2])


def euler(deg):
    """Euler XYZ do Blender em graus -> (roll, pitch, yaw) da Unreal."""
    return (deg[0], -deg[1], -deg[2])


def _norm(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def axes(roll, pitch, yaw):
    """Eixos X, Y e Z de um rotator, como FRotationMatrix da Unreal."""
    r, p, y = (math.radians(a) for a in (roll, pitch, yaw))
    sr, cr, sp, cp, sy, cy = math.sin(r), math.cos(r), math.sin(p), math.cos(p), math.sin(y), math.cos(y)
    x_ax = (cp * cy, cp * sy, sp)
    y_ax = (sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp)
    z_ax = (-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp)
    return x_ax, y_ax, z_ax


def rot_from_xz(forward, up):
    """(roll, pitch, yaw) com X = forward e Z o mais perto possivel de up (como MakeRotFromXZ)."""
    x_ax = _norm(forward)
    y_ax = _norm(_cross(up, x_ax))
    z_ax = _cross(x_ax, y_ax)
    pitch = math.degrees(math.atan2(x_ax[2], math.hypot(x_ax[0], x_ax[1])))
    yaw = math.degrees(math.atan2(x_ax[1], x_ax[0]))
    _, sy_ax, _ = axes(0.0, pitch, yaw)
    roll = math.degrees(math.atan2(_dot(z_ax, sy_ax), _dot(y_ax, sy_ax)))
    return (roll, pitch, yaw)


def unwrap(angles):
    """Evita saltos de 360 graus entre chaves seguidas (orbita do plano 7)."""
    out = []
    for a in angles:
        if out:
            a += 360.0 * round((out[-1] - a) / 360.0)
        out.append(a)
    return out


def to_tick(frame, display, tick):
    """Frame na taxa de exibicao -> frame na resolucao interna. display e tick: (numerador, denominador)."""
    return frame * tick[0] * display[1] // (tick[1] * display[0])


# ------------------------------------------------------------------ autoteste
def blender_matrix(deg):
    """Matriz do Euler XYZ do Blender (R = Rz @ Ry @ Rx), como lista de colunas."""
    a, b, c = (math.radians(d) for d in deg)
    rx = ((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a)))
    ry = ((math.cos(b), 0, math.sin(b)), (0, 1, 0), (-math.sin(b), 0, math.cos(b)))
    rz = ((math.cos(c), -math.sin(c), 0), (math.sin(c), math.cos(c), 0), (0, 0, 1))
    mul = lambda m, n: tuple(tuple(sum(m[i][k] * n[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    r = mul(rz, mul(ry, rx))
    return [tuple(r[i][j] for i in range(3)) for j in range(3)]


def _close(a, b, tol=1e-6):
    return all(abs(x - y) < tol for x, y in zip(a, b))


def _selftest():
    # Euler: a rotacao espelhada (S R S) tem que bater com os eixos do rotator convertido
    for deg in [(0, 0, -24.228), (-110, 0, 180), (55, 0, 30), (12, -37, 251), (0, 80, 0)]:
        c0, c1, c2 = blender_matrix(deg)
        mirrored = (vec(c0), tuple(-v for v in vec(c1)), vec(c2))   # colunas de S R S, com S = diag(1, -1, 1)
        for got, want in zip(axes(*euler(deg)), mirrored):
            assert _close(got, want), (deg, got, want)
    # Camera: forward e up viram os eixos X e Z do rotator
    for fwd, up in [((1, 0, 0), (0, 0, 1)), ((-0.03755, -0.43182, -0.90118), (-0.07807, -0.89779, 0.43344)),
                    ((0.41029, 0.91177, 0.0185), (-0.00759, -0.01687, 0.99983)), ((0, 0, -1), (0, 1, 0))]:
        f, u = _norm(vec(fwd)), _norm(vec(up))
        x_ax, _, z_ax = axes(*rot_from_xz(f, u))
        assert _close(x_ax, f, 1e-5), (fwd, x_ax, f)
        assert _dot(z_ax, u) > 0.9999, (up, z_ax, u)
    assert loc((1, 2, 3)) == (100.0, -200.0, 300.0)
    assert unwrap([170, -170, -10, 100]) == [170, 190, 350, 460]
    assert unwrap([-90, 0, 90, 180, -90]) == [-90, 0, 90, 180, 270]
    assert to_tick(24, (24, 1), (24000, 1)) == 24000
    assert to_tick(1368, (24, 1), (60000, 1)) == 3420000
    print("otq_convert: autoteste OK")


if __name__ == "__main__":
    _selftest()
