"""Direction from price and VWAP, confirmed by OI change or the SNC sums."""

from __future__ import annotations

from typing import Optional

from screen.types import ContractView, NameBar


def price_side(bar: NameBar) -> Optional[str]:
    """Long only above both the open and VWAP. Short only below both."""

    if bar.open <= 0 or bar.vwap <= 0:
        return None
    if bar.close > bar.open and bar.close > bar.vwap:
        return "long"
    if bar.close < bar.open and bar.close < bar.vwap:
        return "short"
    return None


def option_type_for(side: str) -> str:
    return "CE" if side == "long" else "PE"


def pressure_agrees(contract: ContractView, side: str) -> Optional[bool]:
    """True, false, or None when neither OI nor SNC was supplied.

    Open-interest change wins when it is present. Otherwise the Greek
    ladder's SNC sum through 10:00 for this side must exceed the other side.
    """

    if contract.oi_change is not None:
        return contract.oi_change > 0
    if contract.snc_till_10 is None or contract.other_side_snc_till_10 is None:
        return None
    if side == "long":
        return contract.snc_till_10 > contract.other_side_snc_till_10
    return contract.snc_till_10 > contract.other_side_snc_till_10
