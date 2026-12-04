"""Read one one-minute Greek ladder CSV.

The files are named like IDEA_2026-12-29_2026-11-25_greeks_ladder_1min.csv.
Each row is one contract minute. IV, vega, gamma, and the SNC sums through
10:00 are present. Delta and open interest are not.
"""

from __future__ import annotations

import csv
import datetime as dt
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Sequence, TextIO, Union

from screen.types import ContractView

PathLike = Union[str, Path]


@dataclass(frozen=True)
class LadderRow:
    timestamp: dt.datetime
    underlying: str
    expiry: str
    atm_strike: float
    option_type: str
    strike: float
    premium: Optional[float]
    iv_percent: Optional[float]
    vega: Optional[float]
    gamma: Optional[float]
    total_snc_ce: Optional[float]
    total_snc_pe: Optional[float]


def _number(value: Optional[str]) -> Optional[float]:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        number = float(text)
    except ValueError:
        return None
    if number != number:
        return None
    return number


def _stamp(value: str) -> dt.datetime:
    text = str(value).strip().replace("T", " ")[:19]
    if len(text) == 16:
        text += ":00"
    parsed = dt.datetime.strptime(text, "%Y-%m-%d %H:%M:%S")
    return parsed


def read_ladder(source: Union[PathLike, TextIO]) -> list[LadderRow]:
    if isinstance(source, (str, Path)):
        with Path(source).open(newline="", encoding="utf-8-sig") as handle:
            return _read(handle)
    return _read(source)


def _read(handle: TextIO) -> list[LadderRow]:
    reader = csv.DictReader(handle)
    rows: list[LadderRow] = []
    for raw in reader:
        option_type = str(raw.get("option_type") or "").strip().upper()
        if option_type not in {"CE", "PE"}:
            continue
        underlying = str(raw.get("underlying") or "").strip().upper()
        if not underlying:
            continue
        try:
            timestamp = _stamp(str(raw.get("timestamp") or ""))
        except ValueError:
            continue
        strike = _number(raw.get("strike"))
        atm = _number(raw.get("atm_strike"))
        if strike is None or atm is None:
            continue
        rows.append(
            LadderRow(
                timestamp=timestamp,
                underlying=underlying,
                expiry=str(raw.get("expiry") or "").strip(),
                atm_strike=atm,
                option_type=option_type,
                strike=strike,
                premium=_number(raw.get("option_close")),
                iv_percent=_number(raw.get("iv_percent")),
                vega=_number(raw.get("vega")),
                gamma=_number(raw.get("gamma")),
                total_snc_ce=_number(raw.get("Total_Sum_SNC_till_10am_CE")),
                total_snc_pe=_number(raw.get("Total_Sum_SNC_till_10am_PE")),
            )
        )
    return rows


def decision_time(rows: Sequence[LadderRow], clock: dt.time = dt.time(10, 0)) -> dt.datetime:
    """10:00 on the ladder's last session. That is when the SNC sums are filled."""

    if not rows:
        raise ValueError("greek ladder has no rows")
    last = max(row.timestamp for row in rows)
    return dt.datetime.combine(last.date(), clock)


def contracts_at(
    rows: Sequence[LadderRow],
    as_of: dt.datetime,
    lot_size: int,
    underlying: Optional[str] = None,
) -> list[ContractView]:
    """ATM call and put at the last minute at or before `as_of`."""

    names = {row.underlying for row in rows}
    if underlying is None:
        if len(names) != 1:
            raise ValueError("name the underlying when the ladder has more than one")
        underlying = next(iter(names))
    name = underlying.upper()
    pool = [row for row in rows if row.underlying == name and row.timestamp <= as_of]
    if not pool:
        return []
    latest = max(row.timestamp for row in pool)
    at_time = [row for row in pool if row.timestamp == latest]
    contracts: list[ContractView] = []
    for option_type in ("CE", "PE"):
        wing = [row for row in at_time if row.option_type == option_type]
        if not wing:
            continue
        chosen = min(wing, key=lambda row: (0 if row.strike == row.atm_strike else 1, abs(row.strike - row.atm_strike)))
        ce_sum, pe_sum = _snc_pair(chosen, at_time)
        own, other = (ce_sum, pe_sum) if option_type == "CE" else (pe_sum, ce_sum)
        contracts.append(
            ContractView(
                symbol=name,
                option_type=option_type,
                premium=float(chosen.premium or 0.0),
                lot_size=lot_size,
                snc_till_10=own,
                other_side_snc_till_10=other,
                iv_percent=chosen.iv_percent,
                vega=chosen.vega,
                gamma=chosen.gamma,
            )
        )
    return contracts


def _snc_pair(chosen: LadderRow, at_time: Sequence[LadderRow]) -> tuple[Optional[float], Optional[float]]:
    if chosen.total_snc_ce is not None and chosen.total_snc_pe is not None:
        return chosen.total_snc_ce, chosen.total_snc_pe
    for row in at_time:
        if row.total_snc_ce is not None and row.total_snc_pe is not None:
            return row.total_snc_ce, row.total_snc_pe
    return chosen.total_snc_ce, chosen.total_snc_pe
