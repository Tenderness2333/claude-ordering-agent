"""
对话上下文管理：滚动窗口策略，避免长对话耗尽 token
"""
from typing import List, Dict


class ConversationManager:
    """维护一段连续对话，超出窗口后自动丢弃最早的消息"""

    def __init__(self, max_turns: int = 10):
        # 一轮 = user + assistant 两条消息
        self._max_messages = max_turns * 2
        self._messages: List[Dict[str, str]] = []

    def add_user_message(self, content: str) -> None:
        self._messages.append({"role": "user", "content": content})
        self._trim()

    def add_assistant_message(self, content: str) -> None:
        self._messages.append({"role": "assistant", "content": content})
        self._trim()

    def get_messages(self) -> List[Dict[str, str]]:
        """返回符合 Anthropic Messages API 格式的对话列表"""
        return list(self._messages)

    def clear(self) -> None:
        self._messages.clear()

    def __len__(self) -> int:
        return len(self._messages)

    def _trim(self) -> None:
        if len(self._messages) > self._max_messages:
            # 保留最近 N 条，丢弃最早的（成对丢弃，避免出现孤立的 assistant 消息）
            overflow = len(self._messages) - self._max_messages
            if overflow % 2 == 1:
                overflow += 1
            self._messages = self._messages[overflow:]
