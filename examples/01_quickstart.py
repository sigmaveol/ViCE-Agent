"""Ví dụ 01: Chạy thử ReActLoop cơ bản với MockLLM và CalculatorTool.

Chạy lệnh:
    python examples/01_quickstart.py
"""

from __future__ import annotations

from vice_agent.core import MockLLM, ReActLoop
from vice_agent.observability import setup_logging
from vice_agent.tools import ToolRegistry
from vice_agent.tools.builtin import CalculatorTool


def main() -> None:
    setup_logging(level="INFO")

    # 1. Khởi tạo MockLLM đóng giả câu trả lời theo chuẩn ReAct
    llm = MockLLM(
        responses=[
            (
                "Thought: Tôi cần tính (15 * 4) + 20 bằng công cụ calculator.\n"
                "Action: calculator\n"
                'Action Input: {"expression": "(15 * 4) + 20"}'
            ),
            (
                "Thought: Đã có kết quả từ calculator là 80.\n"
                "Final Answer: Kết quả của phép tính (15 * 4) + 20 là 80."
            ),
        ]
    )

    # 2. Đăng ký công cụ
    tools = ToolRegistry()
    tools.register(CalculatorTool())

    # 3. Chạy vòng lặp ReAct
    loop = ReActLoop(llm=llm, tools=tools, max_steps=5)
    task = "Tính (15 * 4) + 20"

    print(f"Task: {task}\n" + "-" * 50)
    state = loop.run(task)

    for idx, step in enumerate(state.steps, start=1):
        print(f"  {idx}. [{step.step_type.value}] {step.content}")

    print("-" * 50)
    print(f"Final Answer: {state.final_answer}")
    print(f"Summary:      {state.summary()}")


if __name__ == "__main__":
    main()
