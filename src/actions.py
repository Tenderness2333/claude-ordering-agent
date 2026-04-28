"""
Action 协议解析器

约定：Claude 在回复中通过 <actions>...</actions> 标签声明业务操作，
内部为 JSON（数组或对象），由本模块解析出操作列表后由 Agent 应用到订单。

示例：
    <actions>
    [
      {"type": "add_item", "item_id": "h001", "quantity": 1},
      {"type": "add_item", "item_id": "s001", "quantity": 2}
    ]
    </actions>
"""
import json
import re
from typing import List, Dict, Any


# DOTALL 让 . 匹配换行；非贪婪匹配避免吃掉相邻标签
_ACTION_PATTERN = re.compile(r"<actions>\s*(.*?)\s*</actions>", re.DOTALL)


def parse_actions(message: str) -> List[Dict[str, Any]]:
    """从消息中提取所有 actions。

    - 同一条消息可能包含多个 <actions> 块（每个块内是数组或单个对象）
    - JSON 解析失败的块会被静默跳过，避免拖累整个对话
    """
    actions: List[Dict[str, Any]] = []

    for raw_block in _ACTION_PATTERN.findall(message):
        try:
            payload = json.loads(raw_block)
        except json.JSONDecodeError:
            continue

        if isinstance(payload, list):
            actions.extend(item for item in payload if isinstance(item, dict))
        elif isinstance(payload, dict):
            actions.append(payload)

    return actions


def strip_actions(message: str) -> str:
    """移除消息中的所有 <actions> 标签，返回面向用户的纯文本"""
    return _ACTION_PATTERN.sub("", message).strip()
