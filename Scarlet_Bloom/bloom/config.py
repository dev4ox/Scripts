import json
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def number(value, low, high):
    return type(value) in (int, float) and low <= value <= high


@dataclass(frozen=True)
class Config:
    palette: dict[str, str]
    petals: int
    density: float
    particles: int
    rotation: float
    glow: float
    durations: list[float]
    greeting: str
    seed: int

    def __post_init__(self):
        if (
            not isinstance(self.palette, dict)
            or set(self.palette) != {"background", "shadow", "scarlet", "light", "green"}
            or not all(
                isinstance(v, str) and re.fullmatch("#[0-9a-fA-F]{6}", v)
                for v in self.palette.values()
            )
        ):
            raise ValueError("palette")
        for key, lo, hi in [("petals", 8, 80), ("particles", 0, 1000), ("seed", 0, 2**32 - 1)]:
            v = getattr(self, key)
            if type(v) is not int or not lo <= v <= hi:
                raise ValueError(key)
        for key, lo, hi in [("density", 0.4, 2), ("rotation", -1, 1), ("glow", 0, 2)]:
            if not number(getattr(self, key), lo, hi):
                raise ValueError(key)
        if (
            not isinstance(self.durations, list)
            or len(self.durations) != 4
            or not all(number(v, 0.1, 3600) for v in self.durations)
        ):
            raise ValueError("durations")
        if not isinstance(self.greeting, str):
            raise TypeError("greeting")


def load(path=ROOT / "configs/default.json"):
    with open(path, encoding="utf-8-sig") as file:
        return Config(**json.load(file))
