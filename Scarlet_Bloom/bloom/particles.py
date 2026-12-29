import numpy as np


class Dust:
    def __init__(self, cfg):
        self.data = np.random.default_rng(cfg.seed + 1).random((4, cfg.particles))

    def sample(self, t):
        x, y, p, s = self.data
        return (
            (x - 0.5) * 7 + 0.16 * np.sin(t * 0.4 + p * 6),
            (y * 7 + t * (0.07 + 0.08 * s)) % 7 - 4.1,
            (0.5 + 0.5 * np.cos(6.28 * p + t * (1 + s))) ** 3,
        )
