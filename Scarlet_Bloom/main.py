import argparse
from datetime import datetime
from time import perf_counter

import pygame as pg

from bloom.animation import frame
from bloom.config import ROOT, load
from bloom.renderer import Renderer


def save(screen, name):
    folder = ROOT / "screenshots"
    folder.mkdir(exist_ok=True)
    pg.image.save(screen, folder / (name + ".png"))


def run(review=False):
    cfg = load()
    pg.init()
    pg.display.set_caption("Scarlet Bloom")
    size = (1000, 800)
    screen = pg.display.set_mode(size, pg.RESIZABLE)
    renderer = Renderer(cfg)
    clock = pg.time.Clock()
    t = 0.0
    paused = full = False
    if review:
        bud = sum(cfg.durations[:2])
        opened = sum(cfg.durations[:3])
        end = sum(cfg.durations) + max(4, len(cfg.greeting) / 13 + 0.1)
        for name, second in [("bud", bud), ("opening", (bud + opened) / 2), ("rose", end)]:
            renderer.draw(screen, frame(second, cfg))
            pg.display.flip()
            save(screen, name)
        for start in [bud, opened]:
            begin = perf_counter()
            for i in range(120):
                pg.event.pump()
                renderer.draw(screen, frame(start + i * cfg.durations[2] / 120, cfg))
                pg.display.flip()
            print(screen.get_size(), start, 120 / (perf_counter() - begin), "FPS")
        return
    while True:
        dt = clock.tick(60) / 1000
        if not paused:
            t += dt
        for e in pg.event.get():
            if e.type == pg.QUIT:
                return
            if e.type == pg.KEYDOWN:
                if e.key == pg.K_ESCAPE:
                    return
                if e.key == pg.K_SPACE:
                    paused = not paused
                if e.key == pg.K_r:
                    t = 0.0
                    paused = False
                if e.key == pg.K_s:
                    save(screen, datetime.now().strftime("shot-%Y%m%d-%H%M%S-%f"))
                if e.key == pg.K_f:
                    if not full:
                        size = screen.get_size()
                    full = not full
                    screen = pg.display.set_mode(
                        (0, 0) if full else size, pg.FULLSCREEN if full else pg.RESIZABLE
                    )
                    clock.tick()
        renderer.draw(screen, frame(t, cfg))
        pg.display.flip()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--review", action="store_true")
    try:
        run(parser.parse_args().review)
    finally:
        pg.quit()
