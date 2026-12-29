"""Perspective projection and depth testing on the character grid."""

import numpy as np

from .lighting import illuminate


def raster(rose, f, size, scale, cw, ch):
    w, h = size
    cols, rows = w // cw + 1, h // ch + 1
    g = rose.greens
    g = g[g[:, 4] <= f.growth]
    x, y, z, light, _ = g.T
    ng = len(g)
    if f.bud > 0:
        points = rose.petals(f.opening)

        px, py, pz = points.reshape(-1, 3).T
        c, s = np.cos(np.float32(f.angle)), np.sin(np.float32(f.angle))
        tilt = np.float32(0.27 * f.opening)
        ct, st = np.cos(tilt), np.sin(tilt)
        rotated = px * s + pz * c
        world = np.stack(
            (px * c - pz * s, py * ct - rotated * st, py * st + rotated * ct), axis=-1
        )
        lum = illuminate(world.reshape(points.shape), rose)
        x = np.concatenate((x, world[:, 0] * f.bud))
        y = np.concatenate((y, world[:, 1] * f.bud))
        z = np.concatenate((z, world[:, 2] * f.bud))
        light = np.concatenate((light, lum.ravel() * (0.89 + 0.11 * f.opening)))
    x = x + f.sway * np.clip((y + 4.63) / 4.63, 0, 1)
    depth = 0.54 * y + 0.842 * z
    zoom = scale / (1 - depth * 0.038)
    ix = ((w * 0.5 + x * zoom) / cw).astype(np.int32)
    iy = ((h * 0.38 - (0.842 * y - 0.54 * z) * zoom) / ch).astype(np.int32)
    valid = (ix >= 0) & (ix < cols) & (iy >= 0) & (iy < rows)
    cell = np.where(valid, iy * cols + ix, rows * cols)
    # Pack depth and sample id so a single reduction resolves occlusion.
    ids = np.arange(len(cell), dtype=np.int64)
    packed = (((depth + 8) * 4096).astype(np.int64) << 20) | ids
    buf = np.zeros(cols * rows + 1, dtype=np.int64)
    np.maximum.at(buf, cell, packed)
    pos = np.flatnonzero(buf[:-1])
    visible = buf[pos] & 0xFFFFF
    density = np.bincount(cell, minlength=len(buf))[pos]
    tone = light[visible] + 0.013 * depth[visible] + 0.007 * np.minimum(4, density)
    levels = (np.clip(tone, 0, 1) * 31).astype(int) + 32 * (visible < ng)
    return zip(pos % cols * cw, pos // cols * ch, levels, strict=True)
