import numpy as np


def illuminate(points, rose):
    dv, du = np.gradient(points, axis=(1, 2))
    nx, ny, nz = np.moveaxis(np.cross(dv, du), -1, 0)
    length = np.sqrt(nx * nx + ny * ny + nz * nz + 1e-14)
    diffuse = abs(nx * (-0.51) + ny * 0.80 + nz * 0.32) / length
    return np.clip((0.15 + 0.65 * diffuse) * rose.veil + rose.lip, 0, 1)
