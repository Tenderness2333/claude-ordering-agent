"""订单状态机的单元测试"""
import pytest

from src.order import Order, OrderStatus


@pytest.fixture
def sample_item():
    return {"id": "h001", "name": "麻婆豆腐", "price": 28}


@pytest.fixture
def another_item():
    return {"id": "s001", "name": "米饭", "price": 3}


class TestOrder:
    def test_initial_state(self):
        order = Order()
        assert order.status == OrderStatus.IDLE
        assert order.total() == 0
        assert len(order) == 0

    def test_add_single_item(self, sample_item):
        order = Order()
        order.add_item(sample_item, 2)
        assert order.status == OrderStatus.COLLECTING
        assert order.total() == 56
        assert len(order) == 2

    def test_add_same_item_increments_quantity(self, sample_item):
        """重复添加同一菜品应累加数量，而非新增一行"""
        order = Order()
        order.add_item(sample_item, 1)
        order.add_item(sample_item, 2)
        assert len(order.items) == 1
        assert order.items[0]["quantity"] == 3
        assert order.total() == 84

    def test_add_zero_or_negative_quantity_ignored(self, sample_item):
        order = Order()
        order.add_item(sample_item, 0)
        order.add_item(sample_item, -1)
        assert len(order.items) == 0

    def test_remove_item(self, sample_item, another_item):
        order = Order()
        order.add_item(sample_item, 1)
        order.add_item(another_item, 1)
        order.remove_item("h001")
        assert len(order.items) == 1
        assert order.items[0]["id"] == "s001"

    def test_remove_last_item_returns_to_idle(self, sample_item):
        order = Order()
        order.add_item(sample_item, 1)
        order.remove_item("h001")
        assert order.status == OrderStatus.IDLE

    def test_update_quantity(self, sample_item):
        order = Order()
        order.add_item(sample_item, 1)
        order.update_quantity("h001", 5)
        assert order.items[0]["quantity"] == 5
        assert order.total() == 140

    def test_update_quantity_to_zero_removes(self, sample_item):
        order = Order()
        order.add_item(sample_item, 3)
        order.update_quantity("h001", 0)
        assert len(order.items) == 0

    def test_confirm_empty_order(self):
        order = Order()
        assert order.confirm() is None
        assert order.status == OrderStatus.IDLE

    def test_confirm_returns_order_id(self, sample_item):
        order = Order()
        order.add_item(sample_item, 1)
        order_id = order.confirm()
        assert order_id is not None
        assert order.status == OrderStatus.CONFIRMED
        assert order.order_id == order_id

    def test_clear_resets_state(self, sample_item):
        order = Order()
        order.add_item(sample_item, 1)
        order.confirm()
        order.clear()
        assert order.status == OrderStatus.IDLE
        assert len(order.items) == 0
        assert order.order_id is None

    def test_total_with_multiple_items(self, sample_item, another_item):
        order = Order()
        order.add_item(sample_item, 1)  # 28
        order.add_item(another_item, 2)  # 6
        assert order.total() == 34

    def test_to_text_empty_order(self):
        order = Order()
        assert "空" in order.to_text()

    def test_to_text_with_items(self, sample_item):
        order = Order()
        order.add_item(sample_item, 2)
        text = order.to_text()
        assert "麻婆豆腐" in text
        assert "56" in text  # 小计
