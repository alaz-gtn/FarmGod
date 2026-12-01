"""Dibuja las luces del brillo de objetos (TGA blancos que el juego tiñe del color de cada tipo y
suma a la escena): glow_halo (un halo redondo y suave), glow_ring (un aro de bordes suaves) y
glow_beam (una columna de luz que se apaga hacia arriba y hacia los lados).

Uso: python -I make_glow.py <carpeta media>
Necesita: pip install pillow
"""
import math
import sys
from pathlib import Path

from PIL import Image

media = Path(sys.argv[1])


def save(alpha_of, w, h, name):
    img = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    px = img.load()
    for y in range(h):
        for x in range(w):
            a = max(0.0, min(1.0, alpha_of(x, y)))
            px[x, y] = (255, 255, 255, round(a * 255))
    img.save(media / name)


def radius(x, y, size):
    c = (size - 1) / 2
    return min(1.0, math.hypot(x - c, y - c) / c)  # 0 in the middle, 1 at the edge (and beyond, in the corners)


# Halo: bright in the middle, gone at the edge
save(lambda x, y: (1 - radius(x, y, 128)) ** 1.8, 128, 128, "glow_halo.tga")
# Ring: a band at 80 % of the radius, soft on both sides
save(lambda x, y: math.exp(-((radius(x, y, 128) - 0.8) / 0.08) ** 2), 128, 128, "glow_ring.tga")


# Beam: a column, brightest in its middle line and at its foot
def beam(x, y):
    across = abs(x - 31.5) / 31.5
    up = 1 - y / 255  # 1 at the top of the image, 0 at its foot
    return (1 - across) ** 2.2 * (1 - up) ** 1.3


save(beam, 64, 256, "glow_beam.tga")
print("luces ->", media)
