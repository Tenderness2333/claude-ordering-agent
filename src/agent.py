"""
Agent 调度层：协调 Claude API、对话上下文、订单状态机
"""
import os
from pathlib import Path
from anthropic import Anthropic

from .actions import parse_actions, strip_actions
from .conversation import ConversationManager
from .menu import Menu
from .order import Order
from .prompts import build_system_prompt


DEFAULT_MENU_PATH = Path(__file__).resolve().parent.parent / "data" / "menu.json"


class OrderingAgent:
    """对话式点餐 Agent。

    负责：
    1. 把用户消息送进 Claude API
    2. 构造系统提示词（注入菜单、当前订单状态、操作协议）
    3. 解析模型回复中的 <actions> 标签，应用到订单
    4. 把面向用户的纯净回复（去掉协议标签）返回给 CLI
    """

    def __init__(
        self,
        api_key: str,
        menu_path: str | Path | None = None,
        model: str | None = None,
        max_turns: int | None = None,
    ):
        self.client = Anthropic(api_key=api_key)
        self.model = model or os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")

        self.menu = Menu(menu_path=menu_path or DEFAULT_MENU_PATH)
        self.order = Order()
        self.conversation = ConversationManager(
            max_turns=max_turns or int(os.getenv("MAX_HISTORY_TURNS", "10"))
        )

    # -------- 对外接口 --------

    def greet(self) -> str:
        return "你好！欢迎光临，请问想吃点什么？我可以帮您推荐菜品或直接点单。"

    def chat(self, user_message: str) -> str:
        """处理一条用户消息，返回面向用户的回复"""
        self.conversation.add_user_message(user_message)

        system_prompt = build_system_prompt(
            menu=self.menu.to_text(),
            current_order=self.order.to_text(),
        )

        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=system_prompt,
            messages=self.conversation.get_messages(),
        )

        full_message = response.content[0].text

        # 1. 解析操作并应用到订单
        actions = parse_actions(full_message)
        for action in actions:
            self._execute_action(action)

        # 2. 移除协议标签，得到给用户看的回复
        user_visible = strip_actions(full_message)

        # 3. 完整消息存入对话历史（让模型在下一轮能"看到"自己上次做了什么）
        self.conversation.add_assistant_message(full_message)

        return user_visible

    def show_order(self) -> str:
        return self.order.to_text()

    def reset(self) -> None:
        self.conversation.clear()
        self.order.clear()

    # -------- 内部方法 --------

    def _execute_action(self, action: dict) -> None:
        """根据 action 类型派发到对应的 Order 方法"""
        action_type = action.get("type")

        if action_type == "add_item":
            item = self.menu.find_by_id(action.get("item_id", ""))
            if item:
                self.order.add_item(item, action.get("quantity", 1))

        elif action_type == "remove_item":
            self.order.remove_item(action.get("item_id", ""))

        elif action_type == "update_quantity":
            self.order.update_quantity(
                action.get("item_id", ""),
                action.get("quantity", 1),
            )

        elif action_type == "confirm":
            self.order.confirm()

        elif action_type == "clear":
            self.order.clear()

        # 未知操作类型：忽略（不抛异常，避免对话中断）
