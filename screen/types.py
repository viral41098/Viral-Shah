"""Plain inputs. Callers fill these from Kite, the Greek ladder, or a replay file."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class SectorMove:
    sector: str
    return_pct: float


@dataclass(frozen=True)
class NameBar:
    """One underlying at the decision clock. Averages are prior sessions only."""

    symbol: str
    sector: str
    open: float
    high: float
    low: float
    close: float
    vwap: float
    volume: float
    avg_range_20: float
    avg_volume_20: float


@dataclass(frozen=True)
class ContractView:
    """The option the screen would study. OI and delta are optional.

    The one-minute Greek ladders on disk have iv, vega, gamma, and SNC sums
    through 10:00, split by CE and PE. They do not have delta or open interest.
    Pass oi_change when a chain snapshot has it. Otherwise pass the ladder's
    Total_Sum_SNC_till_10am for this side and the other side.
    """

    symbol: str
    option_type: str
    premium: float
    lot_size: int
    oi_change: Optional[float] = None
    snc_till_10: Optional[float] = None
    other_side_snc_till_10: Optional[float] = None
    delta: Optional[float] = None
    iv_percent: Optional[float] = None
    vega: Optional[float] = None
    gamma: Optional[float] = None


@dataclass
class Signal:
    symbol: str
    status: str
    reasons: list[str] = field(default_factory=list)
    side: Optional[str] = None
    option_type: Optional[str] = None
    expansion: Optional[float] = None
    premium: Optional[float] = None
    stop_premium: Optional[float] = None
    lots: int = 0
    max_loss_inr: float = 0.0
