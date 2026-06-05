from time import sleep
from vnpy_scripttrader import ScriptEngine
from vnpy.trader.constant import Status
from vnpy.trader.object import OrderData
from vnpy.trader.event import EVENT_ORDER
from vnpy.event import Event


def run(engine: ScriptEngine):
    all_orders = engine.main_engine.get_all_orders()
    engine.write_log(f"合计报单笔数: {len(all_orders)}")

    cancel_orders = sum(1 for order in all_orders if order.status == Status.CANCELLED)
    engine.write_log(f"合计撤单笔数: {cancel_orders}")

    def order_event(event: Event):
        order: OrderData = event.data
        engine.write_log(f"{order}")

    engine.main_engine.event_engine.register(EVENT_ORDER, order_event)

    while engine.strategy_active:
        sleep(1)
