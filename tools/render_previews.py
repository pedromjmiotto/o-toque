"""Renderiza um quadro de previa por plano (marcadores da timeline) e monta uma folha de contato.

Uso:
    python tools/render_previews.py blender/source/L_Clearing_Blockout.blend [frac=0.6] [planos=1,7,8]
Saida: render/previews/<Marcador>.png
"""

import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
args = sys.argv[1:]
blend = next(a for a in args if a.endswith(".blend"))
frac = float(next((a.split("=")[1] for a in args if a.startswith("frac=")), 0.6))
only = next((a.split("=")[1] for a in args if a.startswith("planos=")), None)
only = {int(x) for x in only.split(",")} if only else None

bpy.ops.wm.open_mainfile(filepath=blend)
s = bpy.context.scene
out = ROOT / "render" / "previews"
out.mkdir(parents=True, exist_ok=True)

marks = sorted(s.timeline_markers, key=lambda m: m.frame)
for i, m in enumerate(marks):
    num = int(m.name[1:3])
    if m.camera is None or (only and num not in only):
        continue
    end = marks[i + 1].frame if i + 1 < len(marks) else s.frame_end
    s.frame_set(int(m.frame + (end - m.frame) * frac))
    s.camera = m.camera
    s.render.filepath = str(out / f"{m.name}.png")
    bpy.ops.render.render(write_still=True)
    print("render:", m.name, s.frame_current)
