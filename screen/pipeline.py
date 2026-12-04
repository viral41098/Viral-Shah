"""Join sector, expansion, confirmation, and risk. Missing data is a reject or a blank size.

A sized row is a research candidate with a stop attached. It is not an order.
"""

from __future__ import annotations

from typing import Iterable, Optional, Sequence

from screen.config import ResearchConfig
from screen.confirm import option_type_for, pressure_agrees, price_side
from screen.momentum import expansion_score, move_from_open_pct, tail_sectors
from screen.risk import daily_room_inr, lot_count, max_loss_inr, stop_premium
from screen.types import ContractView, NameBar, SectorMove, Signal


def _contract_for(side: str, contracts: Sequence[ContractView], symbol: str) -> Optional[ContractView]:
    wanted = option_type_for(side)
    for contract in contracts:
        if contract.symbol == symbol and contract.option_type.upper() == wanted:
            return contract
    return None


def _delta_ok(delta: Optional[float], config: ResearchConfig) -> Optional[str]:
    if delta is None:
        return None
    absolute = abs(delta)
    if config.delta_min <= absolute <= config.delta_max:
        return None
    return f"delta {absolute:.2f} outside {config.delta_min:.2f}-{config.delta_max:.2f}"


def screen_session(
    bars: Iterable[NameBar],
    sectors: Iterable[SectorMove],
    contracts: Sequence[ContractView],
    config: ResearchConfig,
    day_loss_inr: float = 0.0,
) -> list[Signal]:
    tails = tail_sectors(sectors, config.sector_tail)
    room = daily_room_inr(config, day_loss_inr)
    signals: list[Signal] = []

    for bar in bars:
        reasons: list[str] = []
        score = expansion_score(bar)
        move = move_from_open_pct(bar)
        if bar.sector not in tails:
            reasons.append("sector not in the strong or weak tail")
        if score is None:
            reasons.append("expansion score unavailable")
        if move is None:
            reasons.append("open is missing")
        elif abs(move) >= config.late_move_pct:
            reasons.append(f"move from open {move:.2f}% is already past the late gate")

        side = price_side(bar)
        if side is None and "open is missing" not in reasons:
            reasons.append("price is not on one side of both the open and VWAP")

        contract = _contract_for(side, contracts, bar.symbol) if side else None
        if side and contract is None:
            reasons.append(f"no {option_type_for(side)} contract was supplied")

        pressure: Optional[bool] = None
        if contract is not None and side is not None:
            pressure = pressure_agrees(contract, side)
            if pressure is None:
                reasons.append("no open-interest change and no SNC sums")
            elif not pressure:
                reasons.append("open interest or SNC does not agree with the price side")
            delta_reason = _delta_ok(contract.delta, config)
            if delta_reason:
                reasons.append(delta_reason)

        hard = [item for item in reasons if item != "no open-interest change and no SNC sums"]
        status = "reject"
        lots = 0
        stop = None
        loss_cap = 0.0
        if hard:
            status = "reject"
        elif contract is None or pressure is not True:
            status = "incomplete"
        elif config.capital_inr <= 0:
            status = "incomplete"
            reasons.append("capital is not set, so size stays zero")
        elif room <= 0:
            status = "reject"
            reasons.append("daily loss room is used up")
        else:
            stop = stop_premium(contract.premium, config)
            loss_cap = min(max_loss_inr(config), room)
            lots = lot_count(contract.premium, contract.lot_size, config, room)
            if lots < 1:
                status = "reject"
                reasons.append("one lot risks more than the max loss")
            else:
                status = "sized"
                room -= loss_cap

        signals.append(
            Signal(
                symbol=bar.symbol,
                status=status,
                reasons=reasons,
                side=side,
                option_type=contract.option_type if contract else None,
                expansion=score,
                premium=contract.premium if contract else None,
                stop_premium=stop,
                lots=lots,
                max_loss_inr=loss_cap if status == "sized" else 0.0,
            )
        )

    signals.sort(key=lambda item: (-(item.expansion or -1.0), item.symbol))
    return signals
