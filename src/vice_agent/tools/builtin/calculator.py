"""CalculatorTool — tool tính toán đơn giản cho agent."""

from __future__ import annotations

import ast
import operator
from collections.abc import Callable
from typing import Any

from vice_agent.tools.base import Tool, ToolError

# Chỉ cho phép các phép toán an toàn
_OPS: dict[type, Callable[..., Any]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def _safe_eval(node: ast.AST) -> float:
    """Đánh giá biểu thức số học an toàn (không eval)."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        left = _safe_eval(node.left)
        right = _safe_eval(node.right)
        return float(_OPS[type(node.op)](left, right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return float(_OPS[type(node.op)](_safe_eval(node.operand)))
    raise ToolError(f"Biểu thức không hợp lệ: {ast.dump(node)}")


class CalculatorTool(Tool):
    """Tool tính toán biểu thức số học."""

    @property
    def name(self) -> str:
        return "calculator"

    @property
    def description(self) -> str:
        return "Tính biểu thức số học (+, -, *, /, %, **). Ví dụ: '(2 + 3) * 4'."

    @property
    def parameters(self) -> dict[str, str]:
        return {"expression": "biểu thức số học, ví dụ '(2 + 3) * 4'"}

    def execute(self, expression: str = "", **_: Any) -> str:
        if not expression.strip():
            raise ToolError("Thiếu tham số 'expression'")
        try:
            tree = ast.parse(expression, mode="eval")
            result = _safe_eval(tree.body)
            # Format gọn: 10.0 -> 10
            if result.is_integer():
                return str(int(result))
            return str(result)
        except ToolError:
            raise
        except Exception as e:
            raise ToolError(f"Lỗi tính toán: {e}") from e
