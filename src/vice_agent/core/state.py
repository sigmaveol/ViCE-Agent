"""AgentState — trạng thái của agent qua các bước suy luận.

Đây là trung tâm dữ liệu của toàn bộ agent. Mọi thứ (messages, steps,
entropy, tool results, metadata) đều nằm ở đây. Router entropy (tuần 5)
sẽ đọc state này để quyết định có offload lên cloud hay không.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any
from uuid import uuid4


class StepType(str, Enum):
    """Loại bước trong một trajectory."""

    THOUGHT = "thought"  # LLM sinh ra suy nghĩ
    ACTION = "action"  # LLM quyết định gọi tool
    OBSERVATION = "observation"  # Kết quả từ tool
    FINAL_ANSWER = "final_answer"  # Câu trả lời cuối


@dataclass
class Step:
    """Một bước đơn lẻ trong trajectory của agent."""

    step_type: StepType
    content: str
    tool_name: str | None = None
    tool_input: dict[str, Any] | None = None
    tool_output: str | None = None
    entropy: float | None = None  # Đo từ logits của LLM (tuần 3+)
    latency_ms: float | None = None
    model_source: str | None = None  # "edge" | "cloud" — ai sinh ra bước này

    def to_dict(self) -> dict[str, Any]:
        """Serialize để log hoặc lưu trữ."""
        return {
            "step_type": self.step_type.value,
            "content": self.content,
            "tool_name": self.tool_name,
            "tool_input": self.tool_input,
            "tool_output": self.tool_output,
            "entropy": self.entropy,
            "latency_ms": self.latency_ms,
            "model_source": self.model_source,
        }


@dataclass
class AgentState:
    """Trạng thái đầy đủ của một phiên agent.

    Một AgentState được tạo ra cho mỗi task. Qua các bước của loop,
    nó tích lũy Step và cuối cùng trả về final_answer.
    """

    task: str
    session_id: str = field(default_factory=lambda: uuid4().hex[:12])
    steps: list[Step] = field(default_factory=list)
    final_answer: str | None = None
    error: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    # Các thuộc tính dùng cho router (tuần 5)
    offload_count: int = 0
    edge_steps: int = 0
    cloud_steps: int = 0

    def add_step(self, step: Step) -> None:
        """Thêm bước mới vào trajectory."""
        self.steps.append(step)
        if step.model_source == "edge":
            self.edge_steps += 1
        elif step.model_source == "cloud":
            self.cloud_steps += 1

    def last_step(self) -> Step | None:
        return self.steps[-1] if self.steps else None

    def is_done(self) -> bool:
        return self.final_answer is not None or self.error is not None

    def add_metadata(self, key: str, value: Any) -> None:
        self.metadata[key] = value

    def summary(self) -> dict[str, Any]:
        """Tóm tắt ngắn gọn để log."""
        return {
            "session_id": self.session_id,
            "task": self.task,
            "num_steps": len(self.steps),
            "edge_steps": self.edge_steps,
            "cloud_steps": self.cloud_steps,
            "offload_count": self.offload_count,
            "final_answer": self.final_answer,
            "error": self.error,
        }
