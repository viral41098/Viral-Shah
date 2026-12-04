"""Research knobs. These are not copied from any published trading method.

TradeFinder does not publish a stop, a size, or an R-Factor formula.
The numbers here are engineering defaults so a backtest can be repeated.
Changing them changes the study. It does not create an edge.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ResearchConfig:
    sector_tail: int = 3
    # Public complaints described a scanner that printed after a move of
    # about 5 percent. 3 percent is a stricter research gate, not his rule.
    late_move_pct: float = 3.0
    premium_stop_frac: float = 0.30
    max_loss_frac: float = 0.005
    max_daily_loss_frac: float = 0.015
    # Applied only when a delta is actually present.
    delta_min: float = 0.35
    delta_max: float = 0.65
    capital_inr: float = 0.0
