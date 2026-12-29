import pygame as pg

from bloom.animation import frame
from bloom.config import load
from bloom.renderer import Renderer


def test_resize(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pg.display.init()
    pg.font.init()
    try:
        cfg = load()
        renderer = Renderer(cfg)
        for size in [(1000, 800), (360, 640), (1280, 540), (640, 480)]:
            surface = pg.display.set_mode(size, pg.RESIZABLE)
            renderer.draw(surface, frame(19, cfg))
            assert renderer.layer.get_size() == size
            pixels = pg.surfarray.array3d(surface)
            assert (pixels[:, :, 0] > 150).sum() > 100
            assert (pixels[:, :, 1] > pixels[:, :, 0]).any()
            renderer.draw(surface, frame(3, cfg))
            assert (
                pg.surfarray.array3d(surface) == pg.Color(cfg.palette["background"])[:3]
            ).all()
    finally:
        pg.quit()
