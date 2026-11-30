"""ReActLoop — vòng lặp reason → act → observe.

Đây là phiên bản baseline (chưa có router entropy).
Tuần 5 sẽ cắm router vào giữa các bước để quyết định offload.

Format output kỳ vọng từ LLM:
    Thought: <suy nghĩ>
    Action: <tool_name>
    Action Input: <json hoặc text>

    ... hoặc ...

    Final Answer: <câu trả lời>
"""

from __future__ import annotations

import json
import re
import time
from typing import Any

from vice_agent.core.llm_client import LLMClient
from vice_agent.core.state import AgentState, Step, StepType
from vice_agent.tools.base import ToolError, ToolRegistry

_PROMPT_TEMPLATE = """Bạn là một AI agent giải quyết task bằng cách dùng tool.

Tools có sẵn:
{tools}

Format bắt buộc cho mỗi bước:
Thought: <suy nghĩ của bạn>
Action: <tên tool>
Action Input: <tham số dạng JSON, ví dụ {{"expression": "2+2"}}>

Khi có câu trả lời cuối cùng:
Thought: <suy nghĩ>
Final Answer: <câu trả lời>

Task: {task}

Lịch sử:
{history}

Bước tiếp theo của bạn:"""


class ReActLoop:
    """Vòng lặp ReAct đơn giản."""

    def __init__(
        self,
        llm: LLMClient,
        tools: ToolRegistry,
        max_steps: int = 8,
    ) -> None:
        self.llm = llm
        self.tools = tools
        self.max_steps = max_steps

    def _format_history(self, state: AgentState) -> str:
        if not state.steps:
            return "(chưa có bước nào)"
        lines = []
        for s in state.steps:
            if s.step_type == StepType.THOUGHT:
                lines.append(f"Thought: {s.content}")
            elif s.step_type == StepType.ACTION:
                lines.append(f"Action: {s.tool_name}")
                lines.append(f"Action Input: {json.dumps(s.tool_input or {})}")
            elif s.step_type == StepType.OBSERVATION:
                lines.append(f"Observation: {s.tool_output}")
        return "\n".join(lines)

    def _parse_response(self, text: str) -> dict[str, Any]:
        """Parse output của LLM thành thought/action/final."""
        # Check Final Answer
        final_match = re.search(r"Final Answer:\s*(.+)", text, re.DOTALL)
        if final_match:
            return {"type": "final", "content": final_match.group(1).strip()}

        # Parse Thought
        thought_match = re.search(r"Thought:\s*(.+?)(?=Action:|$)", text, re.DOTALL)
        thought = thought_match.group(1).strip() if thought_match else ""

        # Parse Action
        action_match = re.search(r"Action:\s*(\w+)", text)
        if not action_match:
            return {"type": "invalid", "content": text, "thought": thought}

        # Parse Action Input
        input_match = re.search(r"Action Input:\s*(.+?)(?=\n\w+:|$)", text, re.DOTALL)
        raw_input = input_match.group(1).strip() if input_match else "{}"

        try:
            tool_input = json.loads(raw_input)
        except json.JSONDecodeError:
            # Fallback: coi như 1 tham số duy nhất
            tool_input = {"expression": raw_input}

        return {
            "type": "action",
            "thought": thought,
            "tool_name": action_match.group(1),
            "tool_input": tool_input,
        }

    def run(self, task: str) -> AgentState:
        """Chạy task, trả về AgentState hoàn chỉnh."""
        state = AgentState(task=task)

        for _ in range(self.max_steps):
            if state.is_done():
                break

            prompt = _PROMPT_TEMPLATE.format(
                tools=self.tools.format_for_prompt(),
                task=task,
                history=self._format_history(state),
            )

            t0 = time.perf_counter()
            try:
                response = self.llm.generate(prompt)
            except Exception as e:
                state.error = f"LLM lỗi: {e}"
                break
            latency = (time.perf_counter() - t0) * 1000

            parsed = self._parse_response(response.text)

            # Lưu thought (nếu có)
            if parsed.get("thought"):
                state.add_step(
                    Step(
                        step_type=StepType.THOUGHT,
                        content=parsed["thought"],
                        entropy=response.entropy,
                        latency_ms=latency,
                        model_source=response.source,
                    )
                )

            if parsed["type"] == "final":
                state.final_answer = parsed["content"]
                state.add_step(
                    Step(
                        step_type=StepType.FINAL_ANSWER,
                        content=parsed["content"],
                        entropy=response.entropy,
                        latency_ms=latency,
                        model_source=response.source,
                    )
                )
                break

            if parsed["type"] == "action":
                tool_name = parsed["tool_name"]
                tool_input = parsed["tool_input"]

                state.add_step(
                    Step(
                        step_type=StepType.ACTION,
                        content=f"Gọi {tool_name}",
                        tool_name=tool_name,
                        tool_input=tool_input,
                        model_source=response.source,
                    )
                )

                # Thực thi tool
                try:
                    output = self.tools.execute(tool_name, **tool_input)
                except ToolError as e:
                    output = f"Lỗi tool: {e}"
                except Exception as e:
                    output = f"Lỗi không mong đợi: {e}"

                state.add_step(
                    Step(
                        step_type=StepType.OBSERVATION,
                        content=output,
                        tool_name=tool_name,
                        tool_output=output,
                        model_source="tool",
                    )
                )
                continue

            # Invalid response — thêm làm thought để thử lại
            state.add_step(
                Step(
                    step_type=StepType.THOUGHT,
                    content=f"[Không parse được] {response.text[:200]}",
                    model_source=response.source,
                )
            )

        else:
            state.error = f"Vượt quá {self.max_steps} bước mà chưa có Final Answer"

        return state
