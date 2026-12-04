"""Read five-minute slot bars from the turnover-burst desk.

A bar has date, open, high, low, close, and volume. A symbol column is
optional when the file is already one name. avg_range_20 and avg_volume_20
are used when the file carries them. Otherwise they are the mean of up to
20 prior sessions in the same file. The current session is not part of that
average.
"""

from __future__ import annotations

import csv
import datetime as dt
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Sequence, TextIO, Union

from screen.types import NameBar

PathLike = Union[str, Path]
BAR_MINUTES = 5


@dataclass(frozen=True)
class SlotBar:
    start: dt.datetime
    symbol: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    avg_range_20: Optional[float] = None
    avg_volume_20: Optional[float] = None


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
    return dt.datetime.strptime(text, "%Y-%m-%d %H:%M:%S")


def read_slot_bars(source: Union[PathLike, TextIO], symbol: Optional[str] = None) -> list[SlotBar]:
    if isinstance(source, (str, Path)):
        with Path(source).open(newline="", encoding="utf-8-sig") as handle:
            bars = _read(handle)
    else:
        bars = _read(source)
    if symbol is None:
        return bars
    name = symbol.upper()
    return [bar for bar in bars if bar.symbol == name]


def _read(handle: TextIO) -> list[SlotBar]:
    reader = csv.DictReader(handle)
    bars: list[SlotBar] = []
    for raw in reader:
        try:
            start = _stamp(str(raw.get("date") or raw.get("timestamp") or ""))
            opened = _number(raw.get("open"))
            high = _number(raw.get("high"))
            low = _number(raw.get("low"))
            close = _number(raw.get("close"))
        except ValueError:
            continue
        if None in (opened, high, low, close):
            continue
        symbol = str(raw.get("symbol") or "").strip().upper()
        volume = _number(raw.get("volume")) or 0.0
        bars.append(
            SlotBar(
                start=start,
                symbol=symbol,
                open=float(opened),
                high=float(high),
                low=float(low),
                close=float(close),
                volume=volume,
                avg_range_20=_number(raw.get("avg_range_20")),
                avg_volume_20=_number(raw.get("avg_volume_20")),
            )
        )
    bars.sort(key=lambda bar: (bar.symbol, bar.start))
    return bars


def _closed(bar: SlotBar, as_of: dt.datetime) -> bool:
    return bar.start + dt.timedelta(minutes=BAR_MINUTES) <= as_of


def session_vwap(bars: Sequence[SlotBar]) -> float:
    weighted = 0.0
    volume = 0.0
    typicals: list[float] = []
    for bar in bars:
        typical = (bar.high + bar.low + bar.close) / 3.0
        typicals.append(typical)
        if bar.volume > 0:
            weighted += typical * bar.volume
            volume += bar.volume
    if volume > 0:
        return weighted / volume
    if not typicals:
        return 0.0
    return sum(typicals) / len(typicals)


def _prior_averages(bars: Sequence[SlotBar], session: dt.date) -> tuple[float, float]:
    by_day: dict[dt.date, list[SlotBar]] = {}
    for bar in bars:
        if bar.start.date() >= session:
            continue
        by_day.setdefault(bar.start.date(), []).append(bar)
    days = sorted(by_day)[-20:]
    if not days:
        return 0.0, 0.0
    ranges: list[float] = []
    volumes: list[float] = []
    for day in days:
        day_bars = by_day[day]
        ranges.append(max(bar.high for bar in day_bars) - min(bar.low for bar in day_bars))
        volumes.append(sum(bar.volume for bar in day_bars))
    return sum(ranges) / len(ranges), sum(volumes) / len(volumes)


def name_bar(
    bars: Sequence[SlotBar],
    symbol: str,
    sector: str,
    as_of: dt.datetime,
) -> Optional[NameBar]:
    name = symbol.upper()
    owned = [bar for bar in bars if not bar.symbol or bar.symbol == name]
    session = [bar for bar in owned if bar.start.date() == as_of.date() and _closed(bar, as_of)]
    if not session:
        return None
    last = session[-1]
    avg_range = last.avg_range_20
    avg_volume = last.avg_volume_20
    if avg_range is None or avg_volume is None:
        hist_range, hist_volume = _prior_averages(owned, as_of.date())
        if avg_range is None:
            avg_range = hist_range
        if avg_volume is None:
            avg_volume = hist_volume
    return NameBar(
        symbol=name,
        sector=sector,
        open=session[0].open,
        high=max(bar.high for bar in session),
        low=min(bar.low for bar in session),
        close=last.close,
        vwap=session_vwap(session),
        volume=sum(bar.volume for bar in session),
        avg_range_20=float(avg_range),
        avg_volume_20=float(avg_volume),
    )
