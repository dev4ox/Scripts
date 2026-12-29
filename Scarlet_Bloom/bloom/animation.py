from dataclasses import dataclass
from math import sin


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


@dataclass(frozen=True)
class Frame:
    time: float
    command: str
    opacity: float
    growth: float
    bud: float
    opening: float
    sparkle: float
    angle: float
    sway: float
    message: str


def frame(t, cfg):
    intro, grow, bloom, rest = cfg.durations
    a = t / intro
    b = (t - intro) / grow
    c = (t - intro - grow) / bloom
    d = (t - intro - grow - bloom) / rest
    elapsed = max(0, t - intro - grow - bloom)
    command = "python bloom.py"
    return Frame(
        t,
        command[: max(0, int((a - 0.13) * 24))],
        1 - smooth((a - 0.82) / 0.18),
        smooth(b / 0.63),
        smooth((b - 0.62) / 0.38),
        smooth(c),
        smooth(d),
        cfg.rotation * (elapsed - 0.5 * sin(2 * min(elapsed, 0.7853981634))),
        0.075 * sin(t * 0.94) * smooth(c),
        cfg.greeting[: max(0, int((t - sum(cfg.durations)) * 13))],
    )
