"""Folha de contato das previas: python tools/contact_sheet.py -> render/previews/_contact_sheet.png"""
from pathlib import Path
from PIL import Image, ImageDraw

d = Path(__file__).resolve().parents[1] / "render" / "previews"
ims = sorted(p for p in d.glob("S*.png"))
w, h, cols = 480, 201, 3
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * (h + 22)), (12, 12, 14))
dr = ImageDraw.Draw(sheet)
for i, p in enumerate(ims):
    x, y = (i % cols) * w, (i // cols) * (h + 22)
    sheet.paste(Image.open(p).convert("RGB").resize((w, h)), (x, y + 22))
    dr.text((x + 6, y + 5), p.stem, fill=(220, 220, 220))
sheet.save(d / "_contact_sheet.png")
