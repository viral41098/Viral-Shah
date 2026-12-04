"""Sector tail plus a range-and-volume sort.

The sort is a substitute. The public R-Factor formula was never published.
Range versus a 20-session average range, times volume versus a 20-session
average volume, uses the two inputs that were named: price range and volume.
"""

from __future__ import annotations

from typing import Iterable, Optional

from screen.types import NameBar, SectorMove


def expansion_score(bar: NameBar) -> Optional[float]:
    if bar.avg_range_20 <= 0 or bar.avg_volume_20 <= 0:
        return None
    if bar.open <= 0 or bar.volume < 0:
        return None
    today_range = bar.high - bar.low
    if today_range < 0:
        return None
    return (today_range / bar.avg_range_20) * (bar.volume / bar.avg_volume_20)


def tail_sectors(moves: Iterable[SectorMove], tail: int) -> set[str]:
    ranked = sorted(moves, key=lambda item: item.return_pct)
    if tail <= 0:
        return set()
    weak = {item.sector for item in ranked[:tail]}
    strong = {item.sector for item in ranked[-tail:]}
    return weak | strong


def move_from_open_pct(bar: NameBar) -> Optional[float]:
    if bar.open <= 0:
        return None
    return (bar.close - bar.open) / bar.open * 100.0
