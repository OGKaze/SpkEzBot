"""Глобальный доступ к конфигурации из хендлеров (инжектится в main.py)."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from config import Config

CFG: "Config" = None  # type: ignore[assignment]


def set_cfg(cfg: "Config") -> None:
    global CFG
    CFG = cfg
