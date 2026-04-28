"""
菜单数据加载与查询
"""
import json
from pathlib import Path
from typing import List, Optional, Dict, Any


class Menu:
    """从 JSON 文件加载菜单，提供查询和文本化能力"""

    def __init__(self, menu_path: str | Path):
        path = Path(menu_path)
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        self.categories = data["categories"]

    def to_text(self) -> str:
        """将菜单格式化为送给 Claude 的可读文本"""
        lines: List[str] = []
        for cat in self.categories:
            lines.append(f"【{cat['name']}】")
            for item in cat["items"]:
                spicy = " 🌶️" if item.get("spicy") else ""
                lines.append(
                    f"  - [{item['id']}] {item['name']} - {item['price']}元{spicy} "
                    f"({item.get('description', '')})"
                )
        return "\n".join(lines)

    def find_by_id(self, item_id: str) -> Optional[Dict[str, Any]]:
        """按菜品 ID 精确查找"""
        if not item_id:
            return None
        for cat in self.categories:
            for item in cat["items"]:
                if item["id"] == item_id:
                    return item
        return None

    def search(self, keyword: str) -> List[Dict[str, Any]]:
        """按关键词模糊搜索（名称或描述匹配）"""
        results: List[Dict[str, Any]] = []
        for cat in self.categories:
            for item in cat["items"]:
                if keyword in item["name"] or keyword in item.get("description", ""):
                    results.append(item)
        return results

    def all_items(self) -> List[Dict[str, Any]]:
        """返回所有菜品的扁平列表"""
        return [item for cat in self.categories for item in cat["items"]]
