"""Validacao antes de exportar: confere um .blend contra as regras do projeto.

Checa:
- unidades (metrico, escala 1.0) e 24 fps;
- nomes de objetos e malhas no padrao Categoria_Nome_NN;
- toda malha registrada em docs/asset_registry.csv;
- toda malha com UV;
- triangulos dentro do orcamento (budget 0 = nao checado);
- escala de objetos positiva e uniforme;
- triangulos atuais iguais aos registrados.

Uso:
    blender --background ARQUIVO.blend --python tools/validate_assets.py
    python tools/validate_assets.py ARQUIVO.blend        (modulo bpy)
Sai com codigo 1 se houver ERRO.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "blender" / "lib"))
import bpy  # noqa: E402
import otq  # noqa: E402

if not bpy.data.filepath:
    blends = [a for a in sys.argv[1:] if a.endswith(".blend")]
    if not blends:
        sys.exit("Informe o arquivo .blend")
    bpy.ops.wm.open_mainfile(filepath=blends[0])

errors, warns = [], []
s = bpy.context.scene
if s.unit_settings.system != "METRIC" or abs(s.unit_settings.scale_length - 1.0) > 1e-6:
    errors.append("Unidades: precisa ser metrico com escala 1.0 (1 unidade = 1 metro)")
if s.render.fps != otq.FPS:
    errors.append(f"FPS {s.render.fps}, esperado {otq.FPS}")

reg = {r["name"]: r for r in otq.read_registry()}
used = {o.data.name for o in bpy.data.objects if o.type == "MESH"}

for me in bpy.data.meshes:
    if me.name not in used:
        continue
    if not otq.NAME_RE.match(me.name):
        errors.append(f"Malha com nome fora do padrao: {me.name}")
    if me.name not in reg:
        errors.append(f"Malha nao registrada: {me.name}")
        continue
    if not me.uv_layers:
        errors.append(f"Sem UV: {me.name}")
    tris = otq.tri_count(me)
    budget = int(reg[me.name]["tris_budget"])
    if budget and tris > budget:
        errors.append(f"{me.name}: {tris} tris acima do orcamento {budget}")
    if str(tris) != reg[me.name]["tris_actual"]:
        warns.append(f"{me.name}: registro diz {reg[me.name]['tris_actual']} tris, malha tem {tris}")

for o in bpy.data.objects:
    if o.type not in {"MESH", "CAMERA", "LIGHT"}:
        continue
    if not otq.NAME_RE.match(o.name):
        errors.append(f"Objeto com nome fora do padrao: {o.name}")
    if o.type == "MESH":
        sc = o.scale
        if min(sc) <= 0:
            errors.append(f"{o.name}: escala negativa ou zero {tuple(sc)}")
        elif max(sc) - min(sc) > 1e-4:
            errors.append(f"{o.name}: escala nao uniforme {tuple(round(v, 3) for v in sc)} (aplique na malha)")

for w in warns:
    print("AVISO:", w)
for e in errors:
    print("ERRO: ", e)
print(f"Validacao: {len(errors)} erro(s), {len(warns)} aviso(s), {len(used)} malhas, "
      f"{sum(1 for o in bpy.data.objects if o.type == 'MESH')} objetos")
sys.exit(1 if errors else 0)
