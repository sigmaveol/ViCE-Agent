"""Unit test cho ReActLoop."""

from vice_agent.core import MockLLM, ReActLoop
from vice_agent.tools import ToolRegistry
from vice_agent.tools.builtin import CalculatorTool


def _make_loop(responses: list[str]) -> ReActLoop:
    tools = ToolRegistry()
    tools.register(CalculatorTool())
    return ReActLoop(llm=MockLLM(responses=responses), tools=tools, max_steps=5)


def test_loop_final_answer_direct() -> None:
    loop = _make_loop(["Thought: xong\nFinal Answer: 42"])
    state = loop.run("trả lời 42")
    assert state.final_answer == "42"
    assert state.error is None


def test_loop_with_tool_call() -> None:
    loop = _make_loop(
        [
            'Thought: tính\nAction: calculator\nAction Input: {"expression": "2+2"}',
            "Thought: xong\nFinal Answer: 4",
        ]
    )
    state = loop.run("tính 2+2")
    assert state.final_answer == "4"
    # Phải có 1 observation chứa "4"
    obs = [s for s in state.steps if s.step_type.value == "observation"]
    assert len(obs) == 1
    assert "4" in obs[0].tool_output
