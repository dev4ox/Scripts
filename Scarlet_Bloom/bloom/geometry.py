"""Coordinates in flower space. Y points up, Z towards the viewer."""

import numpy as np


def grid(rows, cols):
    return np.meshgrid(
        np.linspace(0, 1, rows, dtype="f"), np.linspace(-1, 1, cols, dtype="f"), indexing="ij"
    )


def stem_x(t):
    return 0.25 * np.sin(5.1 * t) * (1 - t) - 0.14 * (1 - t)


class Rose:
    def __init__(self, cfg):
        rng = np.random.default_rng(cfg.seed)
        n = cfg.petals
        i = np.arange(n, dtype="f")[:, None, None]
        # Spiral phyllotaxis. q increases from the heart to the outer skirt.
        q = self.q = ((i + 0.6) / n) ** 0.80

        def jitter():
            return rng.uniform(-1, 1, (n, 1, 1)).astype("f")

        v, u = grid(36, 47)
        base = i * 2.399963 + 0.14 * jitter()
        phase = jitter() * 3
        fold = np.sin(5 * u + phase) + 0.42 * np.sin(10 * u - phase)
        edge = v**6
        theta = (
            base
            + u * (1.45 - 0.67 * q) * (0.64 + 0.36 * np.sin(2.1 * v))
            + 0.8 * v * (1 - q)
            + 0.19 * u * u
        )

        def surface(radius, height, angle):
            return np.stack((radius * np.cos(angle), height, radius * np.sin(angle)), axis=-1)

        rb = (0.07 + 0.61 * np.sin(np.pi * v * 0.91) ** 0.78 + 0.12 * v) * (0.3 + 0.7 * q)
        hb = v * (1.82 - 0.29 * q + 0.09 * jitter()) - 0.26 * u * u * v + 0.04 * fold * edge
        self.closed = surface(rb * (1 - 0.18 * u * u + 0.06 * u), hb, theta + 0.38 * v)
        radius = (0.09 + 2.35 * q) * (0.12 + 0.67 * np.sin(v * 1.65) + 0.21 * v**7)
        radius *= 1 + 0.065 * jitter()
        radius = radius * (1 - 0.29 * u * u + 0.26 * u) + q * (
            0.15 * np.sin(np.pi * v) + 0.065 * fold * edge
        )
        height = v * (1.37 - 0.49 * q * q + 0.18 * jitter()) + 0.14 * q * np.sin(np.pi * v)
        height = (
            height
            + v * (0.18 * u * jitter() - 0.52 * u * u)
            + edge * (0.078 * fold - 0.22 * q + 0.09 * np.sin(phase))
        )
        opened = surface(radius, height, theta)
        self.delta = opened - self.closed
        self.lip = (0.67 * v**19 + 0.15 * abs(u) ** 8).astype("f")
        self.veil = 0.2 + 0.80 * v**2.5
        self.greens = self.foliage()

    def petals(self, opening):
        k = np.clip((opening - 0.32 * (1 - self.q)) / 0.68, 0, 1)
        return self.closed + self.delta * (k * k * (3 - 2 * k))[..., None]

    @staticmethod
    def foliage():
        t, a = grid(180, 14)
        parts = []

        def add(x, y, z, light, birth):
            parts.append(
                np.stack(np.broadcast_arrays(x, y, z, light, birth), axis=-1).reshape(-1, 5)
            )

        add(
            stem_x(t) + 0.055 * np.cos(np.pi * a),
            4.63 * (t - 1),
            0.065 * np.sin(np.pi * a),
            0.57 - 0.26 * np.cos(np.pi * a),
            t,
        )
        v, u = grid(63, 24)
        for start, side, length, rise in [
            (0.32, -1, 1.7, 1.03),
            (0.42, 1, 1.76, 0.81),
            (0.135, 1, 1.12, 0.51),
        ]:
            w = np.sin(np.pi * v) ** 2 * (1 + 0.055 * np.cos(66 * v))
            x = stem_x(start) + side * (length * v - 0.19 * u * w)
            y = (
                4.63 * (start - 1)
                + rise * v
                + 0.25 * np.sin(3.9 * v)
                + 0.08 * v**5
                + 0.32 * u * w
            )
            z = 0.18 * v + 0.24 * abs(u) * w - 0.16 * u * w
            add(
                x,
                y,
                z,
                0.63
                + 0.17 * u
                + 0.38 * np.exp(-abs(u) * 17)
                + 0.1 * np.cos(32 * v - 6 * abs(u)),
                start + 0.28 * v,
            )
        for phi in np.arange(5) * np.pi * 0.4:
            r = 0.08 + 0.72 * v
            angle = phi + 0.5 * u * (1 - v)
            add(
                r * np.cos(angle),
                -0.16 + 0.45 * np.sin(2.9 * v) - 0.05 * v,
                r * np.sin(angle),
                0.6 + 0.23 * u,
                0.91 + 0.09 * v,
            )
        return np.concatenate(parts).astype("f")
