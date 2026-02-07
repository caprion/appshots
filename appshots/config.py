"""Configuration loader — reads appshots.yml."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class Viewport:
    width: int = 1280
    height: int = 800


@dataclass
class Shot:
    name: str
    description: str = ""
    actions: list[dict[str, Any]] = field(default_factory=list)
    full_page: bool = False
    viewport: Viewport | None = None  # per-shot override


@dataclass
class Config:
    base_url: str = "http://127.0.0.1:8000"
    output_dir: str = "./screenshots"
    viewport: Viewport = field(default_factory=Viewport)
    wait_after_load: int = 1000
    dark_mode: bool = False
    shots: list[Shot] = field(default_factory=list)

    @classmethod
    def from_file(cls, path: str | Path) -> Config:
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(f"Config not found: {p}")

        raw = yaml.safe_load(p.read_text(encoding="utf-8"))
        if not raw:
            raise ValueError(f"Empty config: {p}")

        vp_raw = raw.get("viewport", {})
        viewport = Viewport(**vp_raw) if vp_raw else Viewport()

        shots = []
        for s in raw.get("shots", []):
            shot_vp = None
            if "viewport" in s:
                shot_vp = Viewport(**s.pop("viewport"))
            shots.append(Shot(viewport=shot_vp, **s))

        return cls(
            base_url=raw.get("base_url", cls.base_url),
            output_dir=raw.get("output_dir", cls.output_dir),
            viewport=viewport,
            wait_after_load=raw.get("wait_after_load", cls.wait_after_load),
            dark_mode=raw.get("dark_mode", cls.dark_mode),
            shots=shots,
        )
