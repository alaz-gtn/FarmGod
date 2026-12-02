"""Dibuja el aro de un nodo vaciado en el minimapa (node_empty.tga, 32x32): una banda blanca que el
juego tiñe de gris, con un filo oscuro por fuera y por dentro para que se lea sobre cualquier
terreno, y el centro vacío para que el punto con que el juego marca el filón o la hierba se vea a
través.

Uso: python -I make_pins.py <carpeta media>
Necesita: pip install pillow
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

SIZE, SCALE = 32, 8
media = Path(sys.argv[1])

big = SIZE * SCALE
img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
c = big / 2


def disc(r, fill):
    draw.ellipse((c - r, c - r, c + r, c + r), fill=fill)


disc(c * 0.98, (0, 0, 0, 170))  # the dark edge outside
disc(c * 0.86, (255, 255, 255, 255))  # the band
disc(c * 0.66, (0, 0, 0, 170))  # the dark edge inside
disc(c * 0.58, (0, 0, 0, 0))  # the hole
img = img.convert("RGBa").resize((SIZE, SIZE), Image.LANCZOS).convert("RGBA")
img.save(media / "node_empty.tga")
print("aro ->", media)
