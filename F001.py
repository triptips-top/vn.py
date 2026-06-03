from time import sleep
from typing import Sequence
from vnpy_scripttrader import ScriptEngine
from vnpy.trader.object import ContractData, TickData
from vnpy.trader.constant import OptionType


def run(engine: ScriptEngine):
    # 订阅所有主力合约
    vt_symbols = [
        "bu2609.SHFE",
        "rb2610.SHFE",
        "ao2609.SHFE",
        "sp2609.SHFE",
        "FG609.CZCE",
        "TA609.CZCE",
        "RM609.CZCE",
        "MA609.CZCE",
        "SA609.CZCE",
        "SR609.CZCE",
        "m2609.DCE",
        "c2607.DCE",
        "p2609.DCE",
        "eb2607.DCE",
    ]
    engine.subscribe(vt_symbols)
    sleep(5)  # 糟糕的设计 等待订阅完成

    # 获得全部合约信息
    all_contracts = engine.get_all_contracts()
    assert isinstance(all_contracts, Sequence)

    for vt_symbol in vt_symbols:
        # 获得一个合约信息
        contract = engine.get_contract(vt_symbol)
        assert isinstance(contract, ContractData)
        # engine.write_log(f"{contract}")

        # 获得对应的期权合约
        option_contract = [
            c for c in all_contracts if c.option_underlying == contract.symbol
        ]
        # engine.write_log(f"{option_contract}")

        # 获得主力合约最新价
        tick = engine.get_tick(vt_symbol)
        assert isinstance(tick, TickData)
        # engine.write_log(f"{tick}")

        # 获得CALL期权列表
        call = [
            c
            for c in option_contract
            if c.option_type == OptionType.CALL
            and c.option_strike is not None
            and c.option_strike > tick.last_price
            and "MS" not in c.symbol
        ]
        call.sort(key=lambda c: c.option_strike or 0)
        # engine.write_log(f"{call}")

        # 获得PUT期权列表
        put = [
            c
            for c in option_contract
            if c.option_type == OptionType.PUT
            and c.option_strike is not None
            and c.option_strike < tick.last_price
            and "MS" not in c.symbol
        ]
        put.sort(key=lambda c: c.option_strike or 0, reverse=True)
        # engine.write_log(f"{put}")

        # 订阅期权行情
        engine.subscribe([c.vt_symbol for c in call[:3]])
        engine.subscribe([p.vt_symbol for p in put[:3]])
        sleep(5)  # 糟糕的设计 等待订阅完成

        # 计算CALL价差
        c0_tick = engine.get_tick(call[0].vt_symbol)
        assert isinstance(c0_tick, TickData)
        c1_tick = engine.get_tick(call[1].vt_symbol)
        assert isinstance(c1_tick, TickData)
        c2_tick = engine.get_tick(call[2].vt_symbol)
        assert isinstance(c2_tick, TickData)

        assert call[0].option_strike is not None
        assert call[1].option_strike is not None
        assert call[2].option_strike is not None

        # 计算PUT价差
        p0_tick = engine.get_tick(put[0].vt_symbol)
        assert isinstance(p0_tick, TickData)
        p1_tick = engine.get_tick(put[1].vt_symbol)
        assert isinstance(p1_tick, TickData)
        p2_tick = engine.get_tick(put[2].vt_symbol)
        assert isinstance(p2_tick, TickData)

        assert put[0].option_strike is not None
        assert put[1].option_strike is not None
        assert put[2].option_strike is not None

        engine.write_log(f"-------- {vt_symbol} {tick.last_price} --------")

        engine.write_log(
            f"{c0_tick.symbol} {c0_tick.ask_price_1} | {c1_tick.symbol} {c1_tick.bid_price_1} | {c0_tick.ask_price_1-c1_tick.bid_price_1} {call[1].option_strike-call[0].option_strike} {(c0_tick.ask_price_1-c1_tick.bid_price_1)/(call[1].option_strike-call[0].option_strike)*100}%"
        )
        engine.write_log(
            f"{p0_tick.symbol} {p0_tick.ask_price_1} | {p1_tick.symbol} {p1_tick.bid_price_1} | {p0_tick.ask_price_1-p1_tick.bid_price_1} {put[0].option_strike-put[1].option_strike} {(p0_tick.ask_price_1-p1_tick.bid_price_1)/(put[0].option_strike-put[1].option_strike)*100}%"
        )

        engine.write_log(
            f"{c0_tick.symbol} {c0_tick.ask_price_1} | {c2_tick.symbol} {c2_tick.bid_price_1} | {c0_tick.ask_price_1-c2_tick.bid_price_1} {call[2].option_strike-call[0].option_strike} {(c0_tick.ask_price_1-c2_tick.bid_price_1)/(call[2].option_strike-call[0].option_strike)*100}%"
        )
        engine.write_log(
            f"{p0_tick.symbol} {p0_tick.ask_price_1} | {p2_tick.symbol} {p2_tick.bid_price_1} | {p0_tick.ask_price_1-p2_tick.bid_price_1} {put[0].option_strike-put[2].option_strike} {(p0_tick.ask_price_1-p2_tick.bid_price_1)/(put[0].option_strike-put[2].option_strike)*100}%"
        )
