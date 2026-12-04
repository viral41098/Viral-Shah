"""The adapter's candidate list has to match a direct screen_session call."""

import json
from pathlib import Path

from screen.adapt import candidate_row, diff_candidates, load_sectors, main, run_adapter
from screen.config import ResearchConfig
from screen.pipeline import screen_session

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _config() -> ResearchConfig:
    return ResearchConfig(sector_tail=1, capital_inr=1_000_000.0)


def test_ladder_and_slot_bars_match_the_screen():
    result = run_adapter(
        FIXTURES / "idea_greeks_ladder_1min.csv",
        FIXTURES / "idea_slot_bars.csv",
        sector="banks",
        sectors=load_sectors(FIXTURES / "sectors.json"),
        config=_config(),
        lot_size=100,
    )
    direct = screen_session(
        [result.bar],
        result.sectors,
        result.contracts,
        result.config,
        day_loss_inr=result.day_loss_inr,
    )
    assert diff_candidates(result.candidates(), [candidate_row(signal) for signal in direct]) == []
    assert result.bar.symbol == "IDEA"
    assert result.bar.open == 100.0
    assert result.bar.high == 102.0
    assert result.bar.low == 99.5
    assert result.bar.close == 101.0
    assert result.bar.volume == 200.0
    assert result.bar.avg_range_20 == 2.0
    assert result.bar.avg_volume_20 == 100.0
    assert abs(result.bar.vwap - (302.0 / 3.0)) < 1e-9
    call = next(contract for contract in result.contracts if contract.option_type == "CE")
    assert call.premium == 10.0
    assert call.iv_percent == 34.0
    assert call.vega == 0.015
    assert call.gamma == 0.31
    assert call.snc_till_10 == 8.0
    assert call.other_side_snc_till_10 == 2.0
    assert result.signals[0].status == "sized"
    assert result.signals[0].side == "long"
    assert result.signals[0].lots == 16
    assert result.signals[0].stop_premium == 7.0


def test_diff_reports_a_changed_candidate():
    left = [{"symbol": "IDEA", "status": "sized", "lots": 16, "reasons": []}]
    right = [{"symbol": "IDEA", "status": "reject", "lots": 0, "reasons": ["late gate"]}]
    lines = diff_candidates(left, right, fields=("status", "lots", "reasons"))
    assert any("status" in line for line in lines)
    assert any("lots" in line for line in lines)


def test_slot_file_without_a_symbol_column(tmp_path: Path):
    bars = tmp_path / "bars.csv"
    bars.write_text(
        "date,open,high,low,close,volume\n"
        "2026-11-24 09:15:00,100,101,99,100,100\n"
        "2026-11-25 09:15:00,100,101,99.5,100.5,100\n"
        "2026-11-25 09:55:00,100.5,102,100,101,100\n",
        encoding="utf-8",
    )
    result = run_adapter(
        FIXTURES / "idea_greeks_ladder_1min.csv",
        bars,
        sector="banks",
        sectors=load_sectors(FIXTURES / "sectors.json"),
        config=_config(),
        lot_size=100,
    )
    assert result.signals[0].status == "sized"
    assert result.signals[0].lots == 16


def test_cli_diff_exits_clean_when_lists_match(tmp_path: Path):
    payload = {"candidates": [{"symbol": "IDEA", "status": "sized", "lots": 16, "reasons": []}]}
    left = tmp_path / "left.json"
    right = tmp_path / "right.json"
    left.write_text(json.dumps(payload), encoding="utf-8")
    right.write_text(json.dumps(payload), encoding="utf-8")
    assert main(["--diff", str(left), str(right)]) == 0
    payload["candidates"][0]["lots"] = 0
    right.write_text(json.dumps(payload), encoding="utf-8")
    assert main(["--diff", str(left), str(right)]) == 1
