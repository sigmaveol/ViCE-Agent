"""ViCE-Agent command-line interface."""

from __future__ import annotations

import typer
from rich.console import Console
from rich.markup import escape

from vice_agent import __author__, __version__
from vice_agent.observability.log import setup_logging

setup_logging()

console = Console()

app = typer.Typer(
    name="vice-agent",
    help="Cloud-edge routing for AI agents based on token entropy.",
    no_args_is_help=True,
    add_completion=False,
)


@app.command()
def version() -> None:
    """Show ViCE-Agent version and metadata."""
    console.print("vice-agent", f"v{__version__}", style="bold cyan")
    console.print(f"author: {__author__}", style="dim")
    console.print("repo:   https://github.com/sigmaveol/ViCE-Agent", style="dim")


@app.command()
def demo(
    task: str = typer.Option(..., "--task", "-t", help="Task description"),
) -> None:
    """Chạy demo task qua ReActLoop (dùng MockLLM + calculator)."""
    from vice_agent.core import MockLLM, ReActLoop
    from vice_agent.tools import ToolRegistry
    from vice_agent.tools.builtin import CalculatorTool

    mock = MockLLM(
        responses=[
            'Thought: Cần tính toán\nAction: calculator\nAction Input: {"expression": "2+3"}',
            "Thought: Đã có\nFinal Answer: Kết quả là 5",
        ]
    )
    tools = ToolRegistry()
    tools.register(CalculatorTool())
    loop = ReActLoop(llm=mock, tools=tools, max_steps=5)

    console.print()
    console.print("Task:", task, style="bold")
    console.print()

    with console.status("[cyan]Agent đang suy luận...[/cyan]"):
        state = loop.run(task)

    console.print("[bold green]✓ Hoàn tất[/bold green]")
    console.print()
    for i, s in enumerate(state.steps, 1):
        console.print(f"  {i}. [dim]\\[{s.step_type.value}][/dim] {escape(s.content[:100])}")
    console.print()
    console.print("Final Answer:", state.final_answer, style="bold")


@app.command()
def config_check() -> None:
    """Kiểm tra cấu hình môi trường (placeholder)."""
    console.print("[bold]Kiểm tra cấu hình:[/bold]")
    console.print(f"  [green]✓[/green] version: {__version__}")
    console.print("  [yellow]○[/yellow] edge model: chưa cấu hình (tuần 3)")
    console.print("  [yellow]○[/yellow] cloud provider: chưa cấu hình (tuần 4)")


if __name__ == "__main__":
    app()
