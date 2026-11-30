"""Unit test cho AgentState."""

from vice_agent.core.state import AgentState, Step, StepType


def test_state_init() -> None:
    state = AgentState(task="test task")
    assert state.task == "test task"
    assert state.steps == []
    assert state.final_answer is None
    assert not state.is_done()


def test_add_step_updates_counters() -> None:
    state = AgentState(task="t")
    state.add_step(Step(step_type=StepType.THOUGHT, content="x", model_source="edge"))
    state.add_step(Step(step_type=StepType.THOUGHT, content="y", model_source="cloud"))
    assert state.edge_steps == 1
    assert state.cloud_steps == 1


def test_is_done_when_final_answer() -> None:
    state = AgentState(task="t")
    state.final_answer = "done"
    assert state.is_done()
