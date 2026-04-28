"""
CLI 入口
用法: python -m src.main
"""
import os
import sys
from dotenv import load_dotenv

from .agent import OrderingAgent

load_dotenv()


def print_banner() -> None:
    print("=" * 50)
    print("  🍜  Claude 智能点餐 Agent")
    print("=" * 50)
    print("  内置命令:")
    print("    /order  查看当前订单")
    print("    /clear  清空对话与订单")
    print("    /quit   退出")
    print("=" * 50)
    print()


def main() -> None:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("❌ 未找到 ANTHROPIC_API_KEY，请在 .env 中配置")
        sys.exit(1)

    print_banner()

    agent = OrderingAgent(api_key=api_key)
    print(f"🤖 {agent.greet()}\n")

    while True:
        try:
            user_input = input("👤 ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n再见！👋")
            break

        if not user_input:
            continue

        # 内置命令
        if user_input in ("/quit", "/exit"):
            print("再见！👋")
            break
        if user_input == "/order":
            print(f"\n📋 当前订单：\n{agent.show_order()}\n")
            continue
        if user_input == "/clear":
            agent.reset()
            print("✅ 已重置对话和订单\n")
            continue

        try:
            response = agent.chat(user_input)
            print(f"\n🤖 {response}\n")
        except Exception as e:
            print(f"\n⚠️  调用失败：{e}\n")


if __name__ == "__main__":
    main()
