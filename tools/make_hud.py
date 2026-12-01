"""Dibuja las máscaras del HUD de recolección (128x128 TGA, blanco con el alfa que decide cuánto
se ve del mapa del minimapa): hud_hidden (nada), hud_faint (un círculo al 25 %) y hud_round (el
círculo entero, con el borde suave).

Uso: python -I make_hud.py <carpeta media>
Necesita: pip install pillow
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

SIZE, BIG = 128, 512
media = Path(sys.argv[1])


def circle(alpha):
    mask = Image.new("L", (BIG, BIG), 0)
    ImageDraw.Draw(mask).ellipse((8, 8, BIG - 9, BIG - 9), fill=alpha)
    mask = mask.filter(ImageFilter.GaussianBlur(6)).resize((SIZE, SIZE), Image.LANCZOS)
    img = Image.new("RGBA", (SIZE, SIZE), (255, 255, 255, 0))
    img.putalpha(mask)
    return img


Image.new("RGBA", (SIZE, SIZE), (255, 255, 255, 0)).save(media / "hud_hidden.tga")
circle(64).save(media / "hud_faint.tga")
circle(255).save(media / "hud_round.tga")
print("máscaras ->", media)
