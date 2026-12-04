"""Feed one Greek ladder and the slot bars into the screen.

The candidate list is the screen's own output. `diff_candidates` compares
that list with another run, field for field, so a change in ranking, SNC
confirmation, or size shows up as a diff. This is a research join. It does
not place orders and it cannot guarantee a profit.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional, Sequence, Union

from screen.config import ResearchConfig
from screen.ladder import contracts_at, decision_time, read_ladder
from screen.pipeline import screen_session
from screen.slots import name_bar, read_slot_bars
from screen.types import ContractView, NameBar, SectorMove, Signal

SCREEN_FIELDS = (
    "symbol",
    "status",
    "reasons",
    "side",
    "option_type",
    "expansion",
    "premium",
    "stop_premium",
    "lots",
    "max_loss_inr",
)


@dataclass
class AdaptResult:
    as_of: dt.datetime
    bar: NameBar
    contracts: list[ContractView]
    sectors: list[SectorMove]
    signals: list[Signal]
    config: ResearchConfig
    day_loss_inr: float

    def candidates(self) -> list[dict[str, Any]]:
        by_type = {contract.option_type.upper(): contract for contract in self.contracts}
        rows = []
        for signal in self.signals:
            row = candidate_row(signal)
            contract = by_type.get((signal.option_type or "").upper())
            if contract is not None:
                row.update(ladder_fields(contract))
            rows.append(row)
        return rows

    def to_json(self) -> dict[str, Any]:
        return {
            "as_of": self.as_of.strftime("%Y-%m-%d %H:%M:%S"),
            "candidates": self.candidates(),
        }


def candidate_row(signal: Signal) -> dict[str, Any]:
    expansion = None if signal.expansion is None else round(float(signal.expansion), 6)
    return {
        "symbol": signal.symbol,
        "status": signal.status,
        "reasons": list(signal.reasons),
        "side": signal.side,
        "option_type": signal.option_type,
        "expansion": expansion,
        "premium": signal.premium,
        "stop_premium": signal.stop_premium,
        "lots": signal.lots,
        "max_loss_inr": signal.max_loss_inr,
    }


def ladder_fields(contract: ContractView) -> dict[str, Any]:
    return {
        "iv_percent": contract.iv_percent,
        "vega": contract.vega,
        "gamma": contract.gamma,
        "snc_till_10": contract.snc_till_10,
        "other_side_snc_till_10": contract.other_side_snc_till_10,
    }


def diff_candidates(
    left: Sequence[dict[str, Any]],
    right: Sequence[dict[str, Any]],
    fields: Sequence[str] = SCREEN_FIELDS,
) -> list[str]:
    """Line-by-line differences. Empty means the candidate lists match."""

    left_by = {str(row.get("symbol")): row for row in left}
    right_by = {str(row.get("symbol")): row for row in right}
    lines: list[str] = []
    left_order = [str(row.get("symbol")) for row in left]
    right_order = [str(row.get("symbol")) for row in right]
    if left_order != right_order:
        lines.append(f"order {left_order} != {right_order}")
    for symbol in sorted(set(left_by) | set(right_by)):
        if symbol not in left_by:
            lines.append(f"{symbol}: missing on the left")
            continue
        if symbol not in right_by:
            lines.append(f"{symbol}: missing on the right")
            continue
        for field in fields:
            if left_by[symbol].get(field) != right_by[symbol].get(field):
                lines.append(
                    f"{symbol}.{field}: {left_by[symbol].get(field)!r} != {right_by[symbol].get(field)!r}"
                )
    return lines


def load_sectors(path: Union[str, Path]) -> list[SectorMove]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return [SectorMove(sector=str(item["sector"]), return_pct=float(item["return_pct"])) for item in payload]


def run_adapter(
    ladder_path: Union[str, Path],
    bars_path: Union[str, Path],
    sector: str,
    sectors: Sequence[SectorMove],
    config: ResearchConfig,
    as_of: Optional[dt.datetime] = None,
    lot_size: int = 0,
    day_loss_inr: float = 0.0,
) -> AdaptResult:
    ladder = read_ladder(ladder_path)
    if not ladder:
        raise ValueError(f"no greek ladder rows in {ladder_path}")
    names = sorted({row.underlying for row in ladder})
    if len(names) != 1:
        raise ValueError(f"this adapter reads one underlying per ladder file, found {names}")
    symbol = names[0]
    when = as_of or decision_time(ladder)
    bars = read_slot_bars(bars_path)
    if any(bar.symbol for bar in bars):
        bars = [bar for bar in bars if bar.symbol == symbol]
    built = name_bar(bars, symbol, sector, when)
    if built is None:
        raise ValueError(f"no closed 5-minute bars for {symbol} at {when:%Y-%m-%d %H:%M:%S}")
    contracts = contracts_at(ladder, when, lot_size, underlying=symbol)
    signals = screen_session([built], sectors, contracts, config, day_loss_inr=day_loss_inr)
    return AdaptResult(
        as_of=when,
        bar=built,
        contracts=contracts,
        sectors=list(sectors),
        signals=signals,
        config=config,
        day_loss_inr=day_loss_inr,
    )


def _parse_when(text: str) -> dt.datetime:
    stamp = text.strip().replace("T", " ")
    if len(stamp) == 16:
        stamp += ":00"
    return dt.datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Join a Greek ladder and slot bars, then diff candidate lists.")
    parser.add_argument("ladder", nargs="?", help="one-minute Greek ladder CSV")
    parser.add_argument("bars", nargs="?", help="five-minute slot-bar CSV")
    parser.add_argument("--sector", help="sector name for the underlying")
    parser.add_argument("--sectors", help="JSON list of {sector, return_pct}")
    parser.add_argument("--as-of", help="decision clock, YYYY-MM-DD HH:MM:SS. Default 10:00 on the ladder date.")
    parser.add_argument("--lot-size", type=int, default=0)
    parser.add_argument("--capital", type=float, default=0.0)
    parser.add_argument("--day-loss", type=float, default=0.0)
    parser.add_argument("--diff", nargs=2, metavar=("LEFT", "RIGHT"), help="diff two candidate JSON files")
    args = parser.parse_args(argv)

    if args.diff:
        left = _load_candidate_file(args.diff[0])
        right = _load_candidate_file(args.diff[1])
        lines = diff_candidates(left, right)
        if not lines:
            print("candidates match")
            return 0
        print("\n".join(lines))
        return 1

    if not args.ladder or not args.bars or not args.sector or not args.sectors:
        parser.error("ladder, bars, --sector, and --sectors are required")
    config = ResearchConfig(capital_inr=args.capital)
    result = run_adapter(
        args.ladder,
        args.bars,
        sector=args.sector,
        sectors=load_sectors(args.sectors),
        config=config,
        as_of=_parse_when(args.as_of) if args.as_of else None,
        lot_size=args.lot_size,
        day_loss_inr=args.day_loss,
    )
    json.dump(result.to_json(), sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


def _load_candidate_file(path: str) -> list[dict[str, Any]]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(payload, dict):
        payload = payload.get("candidates", [])
    if not isinstance(payload, list):
        raise SystemExit(f"{path} is not a candidate list")
    return payload


if __name__ == "__main__":
    raise SystemExit(main())
