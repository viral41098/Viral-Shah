"""Size from a declared max loss and a premium stop. No stop means no size."""

from __future__ import annotations

import math
from typing import Optional

from screen.config import ResearchConfig


def max_loss_inr(config: ResearchConfig) -> float:
    if config.capital_inr <= 0 or config.max_loss_frac <= 0:
        return 0.0
    return config.capital_inr * config.max_loss_frac


def daily_room_inr(config: ResearchConfig, day_loss_inr: float) -> float:
    if config.capital_inr <= 0 or config.max_daily_loss_frac <= 0:
        return 0.0
    budget = config.capital_inr * config.max_daily_loss_frac
    return max(0.0, budget - max(0.0, day_loss_inr))


def stop_premium(premium: float, config: ResearchConfig) -> Optional[float]:
    if premium <= 0 or not 0 < config.premium_stop_frac < 1:
        return None
    return premium * (1.0 - config.premium_stop_frac)


def lot_count(premium: float, lot_size: int, config: ResearchConfig, room_inr: float) -> int:
    stop = stop_premium(premium, config)
    loss_cap = min(max_loss_inr(config), room_inr)
    if stop is None or lot_size <= 0 or loss_cap <= 0:
        return 0
    risk_per_lot = (premium - stop) * lot_size
    if risk_per_lot <= 0:
        return 0
    return max(0, int(math.floor(loss_cap / risk_per_lot)))
