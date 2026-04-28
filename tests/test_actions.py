"""Action 协议解析的单元测试"""
import pytest

from src.actions import parse_actions, strip_actions


class TestParseActions:
    def test_parse_single_action_object(self):
        msg = """好的，已加入。
<actions>
{"type": "add_item", "item_id": "h001", "quantity": 1}
</actions>"""
        actions = parse_actions(msg)
        assert len(actions) == 1
        assert actions[0]["type"] == "add_item"
        assert actions[0]["item_id"] == "h001"

    def test_parse_action_array(self):
        msg = """<actions>
[
  {"type": "add_item", "item_id": "h001", "quantity": 1},
  {"type": "add_item", "item_id": "s001", "quantity": 2}
]
</actions>"""
        actions = parse_actions(msg)
        assert len(actions) == 2
        assert actions[1]["item_id"] == "s001"
        assert actions[1]["quantity"] == 2

    def test_parse_no_actions(self):
        """普通对话不应解析出操作"""
        msg = "我们有麻婆豆腐和水煮鱼，您想点哪个？"
        assert parse_actions(msg) == []

    def test_parse_invalid_json_skipped(self):
        """JSON 损坏时应静默跳过，不抛异常"""
        msg = """<actions>
{ this is not valid json }
</actions>"""
        assert parse_actions(msg) == []

    def test_parse_multiple_blocks(self):
        """同一消息中的多个 actions 块应全部解析"""
        msg = """先添加菜品。
<actions>
[{"type": "add_item", "item_id": "h001", "quantity": 1}]
</actions>
然后确认。
<actions>
{"type": "confirm"}
</actions>"""
        actions = parse_actions(msg)
        assert len(actions) == 2
        assert actions[0]["type"] == "add_item"
        assert actions[1]["type"] == "confirm"

    def test_parse_empty_message(self):
        assert parse_actions("") == []


class TestStripActions:
    def test_strip_removes_actions(self):
        msg = """好的，已加入。
<actions>
{"type": "add_item", "item_id": "h001", "quantity": 1}
</actions>"""
        result = strip_actions(msg)
        assert "<actions>" not in result
        assert "好的，已加入。" in result

    def test_strip_no_actions_returns_trimmed(self):
        msg = "  你好，欢迎光临！  "
        assert strip_actions(msg) == "你好，欢迎光临！"

    def test_strip_multiple_blocks(self):
        msg = """前文
<actions>{"type":"a"}</actions>
中间
<actions>{"type":"b"}</actions>
后文"""
        result = strip_actions(msg)
        assert "<actions>" not in result
        assert "前文" in result
        assert "中间" in result
        assert "后文" in result
