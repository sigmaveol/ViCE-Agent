"""ViCE-Agent command-line interface."""

import typer

from vice_agent import __version__

app = typer.Typer(
    name="vice-agent",
    help="Cloud-edge routing for AI agents based on token entropy.",
    no_args_is_help=True,
)


@app.command()
def version() -> None:
    """Show ViCE-Agent version."""
    typer.echo(f"vice-agent v{__version__}")


@app.command()
def demo(task: str = typer.Option(..., help="Task description to run")) -> None:
    """Run a demo task (placeholder — sẽ triển khai ở tuần 2)."""
    typer.echo(f"[Demo] Task: {task}")
    typer.echo("[Demo] Router logic sẽ được triển khai ở tuần 2.")


if __name__ == "__main__":
    app()