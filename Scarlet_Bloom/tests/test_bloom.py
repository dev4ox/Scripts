from dataclasses import replace

import numpy as np
import pytest

from bloom.animation import frame
from bloom.config import load
from bloom.geometry import Rose
from bloom.lighting import illuminate
from bloom.particles import Dust
from bloom.projection import raster

CFG = load()


def test_shape_and_limits():
    rose = Rose(CFG)
    closed, opened = rose.petals(0), rose.petals(1)
    assert closed.shape[0] == CFG.petals and closed.shape[-1] == 3
    assert np.ptp(opened[..., 0]) > 2 * np.ptp(closed[..., 0])
    assert np.ptp(opened[..., 2]) > 3 and np.ptp(opened[..., 1]) > 1
    np.testing.assert_array_equal(closed, rose.petals(-0.1))
    np.testing.assert_allclose(opened, rose.petals(1.1), atol=1e-6)
    assert np.min(rose.greens[:, 1]) < -4


@pytest.mark.parametrize("count", [8, 32, 80])
def test_finite(count):
    rose = Rose(replace(CFG, petals=count))
    assert np.isfinite(rose.greens).all()
    for k in np.linspace(0, 1, 7):
        points = rose.petals(float(k))
        assert np.isfinite(points).all()
        light = illuminate(points, rose)
        assert 0 <= light.min() < light.max() <= 1


def test_seed():
    a, b = Rose(CFG), Rose(load())
    np.testing.assert_array_equal(a.petals(0.55), b.petals(0.55))
    np.testing.assert_array_equal(Dust(CFG).sample(16), Dust(load()).sample(16))
    assert not np.array_equal(a.closed, Rose(replace(CFG, seed=1)).closed)


def test_timeline():
    assert frame(0, CFG).command == ""
    assert frame(2.4, CFG).command == "python bloom.py"
    assert frame(3, CFG).growth == 0
    assert 0 < frame(4, CFG).growth < 1
    assert frame(6, CFG).bud == 1 and frame(6, CFG).opening == 0
    assert frame(9, CFG).opening == 0.5
    assert frame(12, CFG).opening == 1
    assert frame(15, CFG).sparkle == 1 and not frame(15, CFG).message
    assert frame(16, CFG).message == CFG.greeting[:13]
    assert frame(20, CFG).message == CFG.greeting
    assert frame(20, CFG).angle > frame(16, CFG).angle


@pytest.mark.parametrize("t", [3, 6, 12, 15])
def test_continuity(t):
    before, after = frame(t - 1e-6, CFG), frame(t + 1e-6, CFG)
    for attr in ("opacity", "growth", "bud", "opening", "angle", "sparkle", "sway"):
        assert abs(getattr(before, attr) - getattr(after, attr)) < 1e-5


@pytest.mark.parametrize(
    ("key", "bad"),
    [
        ("palette", {}),
        ("palette", dict(CFG.palette, green="#GGGGGG")),
        ("seed", -1),
        ("petals", True),
        ("density", float("nan")),
        ("particles", 1001),
        ("rotation", float("inf")),
        ("glow", -1),
        ("durations", [1, 2]),
        ("durations", [1, 2, 0, 4]),
        ("greeting", 123),
    ],
)
def test_invalid(key, bad):
    with pytest.raises((TypeError, ValueError), match=key):
        replace(CFG, **{key: bad})


def test_depth_buffer():
    cells = list(raster(Rose(CFG), frame(14, CFG), (800, 800), 108, 5, 8))
    assert len({(x, y) for x, y, _ in cells}) == len(cells) > 1000
    assert all(0 <= level < 64 for _, _, level in cells)
    assert any(level >= 32 for _, _, level in cells)
