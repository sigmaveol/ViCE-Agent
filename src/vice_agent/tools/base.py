"""Tool — interface cho mọi công cụ agent có thể gọi.

Mỗi tool tự mô tả:
- name: định danh
- description: giải thích ngắn (đưa vào prompt)
- parameters: schema tham số (dict đơn giản)
- execute(): logic thực thi

Registry tự quản lý việc đăng ký và gọi tool theo tên.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class ToolError(Exception):
    """Lỗi khi thực thi tool (khác với lỗi lập trình)."""


class Tool(ABC):
    """Interface chung cho mọi tool."""

    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def description(self) -> str: ...

    @property
    def parameters(self) -> dict[str, str]:
        """Schema tham số dạng đơn giản: {tên: mô tả}."""
        return {}

    @abstractmethod
    def execute(self, **kwargs: Any) -> str:
        """Thực thi tool, trả về string output."""
        ...

    def spec(self) -> str:
        """Format spec để đưa vào prompt cho LLM."""
        params = ", ".join(f"{k}: {v}" for k, v in self.parameters.items())
        return f"- {self.name}({params}): {self.description}"


class ToolRegistry:
    """Quản lý tập tool có sẵn."""

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        if tool.name in self._tools:
            raise ValueError(f"Tool '{tool.name}' đã tồn tại")
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        if name not in self._tools:
            raise ToolError(f"Tool '{name}' không tồn tại")
        return self._tools[name]

    def execute(self, name: str, **kwargs: Any) -> str:
        return self.get(name).execute(**kwargs)

    def list_tools(self) -> list[Tool]:
        return list(self._tools.values())

    def format_for_prompt(self) -> str:
        """Format toàn bộ tool spec để chèn vào system prompt."""
        if not self._tools:
            return "(không có tool nào)"
        return "\n".join(t.spec() for t in self._tools.values())
