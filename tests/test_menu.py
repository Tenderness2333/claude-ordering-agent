"""菜单加载与查询的单元测试"""
from pathlib import Path

import pytest

from src.menu import Menu


MENU_PATH = Path(__file__).resolve().parent.parent / "data" / "menu.json"


@pytest.fixture
def menu():
    return Menu(menu_path=MENU_PATH)


class TestMenu:
    def test_load_categories(self, menu):
        assert len(menu.categories) > 0

    def test_to_text_contains_items(self, menu):
        text = menu.to_text()
        assert "麻婆豆腐" in text
        assert "h001" in text  # ID 必须出现，否则 LLM 无法引用

    def test_find_by_id_existing(self, menu):
        item = menu.find_by_id("h001")
        assert item is not None
        assert item["name"] == "麻婆豆腐"
        assert item["price"] == 28

    def test_find_by_id_missing(self, menu):
        assert menu.find_by_id("nonexistent") is None
        assert menu.find_by_id("") is None

    def test_search_by_keyword(self, menu):
        results = menu.search("辣")
        assert len(results) > 0
        # 至少应该包含麻辣相关菜品
        names = [r["name"] for r in results]
        assert any("麻婆" in n or "辣" in n for n in names)

    def test_search_no_match(self, menu):
        assert menu.search("披萨") == []

    def test_all_items_flat_list(self, menu):
        items = menu.all_items()
        assert len(items) > 0
        # 每一项都应有完整字段
        for item in items:
            assert "id" in item
            assert "name" in item
            assert "price" in item
