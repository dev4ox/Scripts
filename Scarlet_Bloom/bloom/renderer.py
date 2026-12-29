import pygame as pg

from .geometry import Rose
from .particles import Dust
from .projection import raster


def layout(size, density):
    w, h = size
    scale = min(w / 6.5, h / 7.35)
    cell = max(4, round(scale * 0.044 / density))
    return scale, cell, round(cell * 1.6)


def font(size):
    return pg.font.SysFont("consolas,dejavusansmono,menlo,couriernew", size)


class Renderer:
    def __init__(self, cfg):
        self.cfg = cfg
        self.rose = Rose(cfg)
        self.dust = Dust(cfg)
        self.colors = {k: pg.Color(v) for k, v in cfg.palette.items()}
        self.size = None

    def resize(self, size):
        self.size = size
        w, h = size
        self.scale, self.cw, self.ch = layout(size, self.cfg.density)
        self.label = font(
            max(10, round(min(h * 0.032, w / max(16, len(self.cfg.greeting)) * 1.45)))
        )
        self.typeface = font(max(11, round(min(h * 0.038, w * 0.075))))
        self.atlas = []
        ramp = ".,:;ir+*#%@"
        face = font(round(self.ch * 1.14))
        for green in (False, True):
            for level in range(32):
                tone = level / 31
                p = self.colors
                if green:
                    color = p["background"].lerp(p["green"], min(1, tone * 1.42))
                    color = color.lerp("#9BD7A2", max(0, tone - 0.64) * 1.95)
                elif tone < 0.55:
                    color = p["shadow"].lerp(p["scarlet"], tone / 0.55)
                else:
                    color = p["scarlet"].lerp(p["light"], (tone - 0.55) / 0.45)
                glyph = face.render(
                    ramp[int((0.11 + 0.89 * tone) * (len(ramp) - 1))], True, color
                )
                self.atlas.append(pg.transform.smoothscale(glyph, (self.cw, self.ch)))
        self.layer = pg.Surface(size).convert()

    def draw(self, screen, f):
        if screen.get_size() != self.size:
            self.resize(screen.get_size())
        w, h = self.size
        screen.fill(self.colors["background"])
        if f.growth > 0:
            layer = self.layer
            layer.fill("black")
            layer.fblits(
                [
                    (self.atlas[k], (int(x), int(y)))
                    for x, y, k in raster(self.rose, f, self.size, self.scale, self.cw, self.ch)
                ]
            )
            if self.cfg.glow:
                small = pg.transform.smoothscale(layer, (max(1, w // 12), max(1, h // 12)))
                blur = pg.transform.box_blur(small, 1)
                blur.fill((int(126 * self.cfg.glow),) * 3, special_flags=pg.BLEND_RGB_MULT)
                halo = pg.transform.smoothscale(blur, self.size)
                for _ in range(2):
                    screen.blit(halo, (0, 0), special_flags=pg.BLEND_RGB_ADD)
            screen.blit(layer, (0, 0), special_flags=pg.BLEND_RGB_ADD)
        if f.sparkle:
            for x, y, b in zip(*self.dust.sample(f.time), strict=True):
                power = b * f.sparkle * min(1, (y + 4.1) * 2, (2.9 - y) * 2)
                if power > 0.035:
                    point = (int(w * 0.5 + x * self.scale), int(h * 0.41 - y * self.scale))
                    color = self.colors["background"].lerp(self.colors["light"], power * 0.83)
                    pg.draw.circle(screen, color, point, 1 + int(power > 0.86))
        if f.opacity:
            text = self.typeface.render(
                "> " + f.command + ("_" if int(f.time * 2) % 2 == 0 else " "), True, "#E7DDD9"
            )
            text.set_alpha(round(255 * f.opacity))
            screen.blit(
                text,
                (
                    w // 2 - self.typeface.size("> python bloom.py_")[0] // 2,
                    h // 2 - text.get_height() // 2,
                ),
            )
        if f.message:
            label = self.label.render(f.message, True, "#FFAFB8")
            screen.blit(
                label, ((w - self.label.size(self.cfg.greeting)[0]) // 2, int(h * 0.915))
            )
