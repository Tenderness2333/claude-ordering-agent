"""
订单状态机

状态流转：
    [空闲] --add--> [收集中] --add/remove--> [收集中]
                       |
                    confirm
                       v
                   [已确认]
"""
from datetime import datetime
from enum import Enum
from typing import List, Dict, Any, Optional


class OrderStatus(Enum):
    IDLE = "空闲"
    COLLECTING = "收集中"
    CONFIRMED = "已确认"


class Order:
    """购物车 + 状态机。

    items 中每项形如 {"id", "name", "price", "quantity"}
    """

    def __init__(self):
        self.items: List[Dict[str, Any]] = []
        self.status: OrderStatus = OrderStatus.IDLE
        self.order_id: Optional[str] = None

    def add_item(self, menu_item: Dict[str, Any], quantity: int = 1) -> None:
        if quantity <= 0:
            return

        # 已存在则累加数量
        for line in self.items:
            if line["id"] == menu_item["id"]:
                line["quantity"] += quantity
                self.status = OrderStatus.COLLECTING
                return

        self.items.append({
            "id": menu_item["id"],
            "name": menu_item["name"],
            "price": menu_item["price"],
            "quantity": quantity,
        })
        self.status = OrderStatus.COLLECTING

    def remove_item(self, item_id: str) -> None:
        self.items = [it for it in self.items if it["id"] != item_id]
        if not self.items:
            self.status = OrderStatus.IDLE

    def update_quantity(self, item_id: str, quantity: int) -> None:
        if quantity <= 0:
            self.remove_item(item_id)
            return
        for line in self.items:
            if line["id"] == item_id:
                line["quantity"] = quantity
                return

    def total(self) -> int:
        return sum(line["price"] * line["quantity"] for line in self.items)

    def confirm(self) -> Optional[str]:
        """确认订单，返回订单号；若订单为空则不确认"""
        if not self.items:
            return None
        self.status = OrderStatus.CONFIRMED
        self.order_id = datetime.now().strftime("%Y%m%d%H%M%S")
        return self.order_id

    def clear(self) -> None:
        self.items.clear()
        self.status = OrderStatus.IDLE
        self.order_id = None

    def to_text(self) -> str:
        if not self.items:
            return "（订单为空）"

        lines = [f"订单状态：{self.status.value}"]
        if self.order_id:
            lines.append(f"订单号：#{self.order_id}")
        for line in self.items:
            subtotal = line["price"] * line["quantity"]
            lines.append(
                f"  - {line['name']} x{line['quantity']} "
                f"({line['price']}元/份) = {subtotal}元"
            )
        lines.append(f"合计：{self.total()}元")
        return "\n".join(lines)

    def __len__(self) -> int:
        return sum(line["quantity"] for line in self.items)
