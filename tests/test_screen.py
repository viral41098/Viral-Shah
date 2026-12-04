"""The screen must reject late names, disagreeing pressure, and unsized risk."""

from screen.config import ResearchConfig
from screen.pipeline import screen_session
from screen.types import ContractView, NameBar, SectorMove


def _bar(symbol: str, sector: str, close: float, high: float, low: float) -> NameBar:
    return NameBar(
        symbol=symbol,
        sector=sector,
        open=100.0,
        high=high,
        low=low,
        close=close,
        vwap=100.0,
        volume=200.0,
        avg_range_20=2.0,
        avg_volume_20=100.0,
    )


def _sectors() -> list[SectorMove]:
    return [
        SectorMove("banks", 1.5),
        SectorMove("it", 0.4),
        SectorMove("pharma", -1.2),
        SectorMove("auto", 0.1),
    ]


def _call(symbol: str, oi: float = 1000.0, delta: float = 0.45) -> ContractView:
    return ContractView(
        symbol=symbol,
        option_type="CE",
        premium=10.0,
        lot_size=100,
        oi_change=oi,
        delta=delta,
    )


def _config() -> ResearchConfig:
    return ResearchConfig(sector_tail=1, capital_inr=1_000_000.0)


def test_sized_when_sector_expansion_oi_and_stop_agree():
    bars = [_bar("HDFCBANK", "banks", close=101.0, high=102.0, low=99.5)]
    signals = screen_session(bars, _sectors(), [_call("HDFCBANK")], _config())
    assert len(signals) == 1
    signal = signals[0]
    assert signal.status == "sized"
    assert signal.side == "long"
    assert signal.option_type == "CE"
    assert signal.lots == 16
    assert signal.stop_premium == 7.0
    assert signal.max_loss_inr == 5000.0


def test_late_move_is_rejected():
    bars = [_bar("HDFCBANK", "banks", close=104.0, high=105.0, low=100.0)]
    signals = screen_session(bars, _sectors(), [_call("HDFCBANK")], _config())
    assert signals[0].status == "reject"
    assert signals[0].lots == 0
    assert any("late gate" in reason for reason in signals[0].reasons)


def test_oi_disagreement_is_rejected():
    bars = [_bar("HDFCBANK", "banks", close=101.0, high=102.0, low=99.5)]
    signals = screen_session(bars, _sectors(), [_call("HDFCBANK", oi=-10)], _config())
    assert signals[0].status == "reject"
    assert any("does not agree" in reason for reason in signals[0].reasons)


def test_snc_can_confirm_when_oi_is_absent():
    bars = [_bar("HDFCBANK", "banks", close=101.0, high=102.0, low=99.5)]
    contract = ContractView(
        symbol="HDFCBANK",
        option_type="CE",
        premium=10.0,
        lot_size=100,
        snc_till_10=5.0,
        other_side_snc_till_10=1.0,
    )
    signals = screen_session(bars, _sectors(), [contract], _config())
    assert signals[0].status == "sized"


def test_missing_pressure_does_not_invent_a_size():
    bars = [_bar("HDFCBANK", "banks", close=101.0, high=102.0, low=99.5)]
    contract = ContractView(symbol="HDFCBANK", option_type="CE", premium=10.0, lot_size=100)
    signals = screen_session(bars, _sectors(), [contract], _config())
    assert signals[0].status == "incomplete"
    assert signals[0].lots == 0


def test_sector_outside_the_tail_is_rejected():
    bars = [_bar("TCS", "it", close=101.0, high=102.0, low=99.5)]
    signals = screen_session(bars, _sectors(), [_call("TCS")], _config())
    assert signals[0].status == "reject"
    assert any("sector" in reason for reason in signals[0].reasons)


def test_daily_room_blocks_a_second_sized_name():
    bars = [
        _bar("HDFCBANK", "banks", close=101.0, high=103.0, low=99.0),
        _bar("ICICIBANK", "banks", close=101.0, high=102.5, low=99.5),
    ]
    contracts = [_call("HDFCBANK"), _call("ICICIBANK")]
    config = ResearchConfig(
        sector_tail=1,
        capital_inr=1_000_000.0,
        max_loss_frac=0.01,
        max_daily_loss_frac=0.01,
    )
    signals = screen_session(bars, _sectors(), contracts, config)
    sized = [item for item in signals if item.status == "sized"]
    blocked = [item for item in signals if item.status == "reject"]
    assert len(sized) == 1
    assert any("daily loss room" in reason for item in blocked for reason in item.reasons)


def test_zero_capital_stays_incomplete():
    bars = [_bar("HDFCBANK", "banks", close=101.0, high=102.0, low=99.5)]
    signals = screen_session(bars, _sectors(), [_call("HDFCBANK")], ResearchConfig(sector_tail=1))
    assert signals[0].status == "incomplete"
    assert signals[0].lots == 0
