"""Unit test cho tools."""

import pytest

from vice_agent.tools import ToolError, ToolRegistry
from vice_agent.tools.builtin import CalculatorTool


def test_calculator_basic() -> None:
    calc = CalculatorTool()
    assert calc.execute(expression="2+3") == "5"
    assert calc.execute(expression="10/2") == "5"
    assert calc.execute(expression="(2+3)*4") == "20"


def test_calculator_rejects_invalid() -> None:
    calc = CalculatorTool()
    with pytest.raises(ToolError):
        calc.execute(expression="__import__('os')")


def test_registry_register_and_execute() -> None:
    reg = ToolRegistry()
    reg.register(CalculatorTool())
    assert reg.execute("calculator", expression="1+1") == "2"


def test_registry_unknown_tool() -> None:
    reg = ToolRegistry()
    with pytest.raises(ToolError):
        reg.execute("nonexistent")
