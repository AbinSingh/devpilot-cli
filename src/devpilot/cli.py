import typer
from openai import (
    APIConnectionError,
    APIStatusError,
    AuthenticationError,
    BadRequestError,
    RateLimitError,
)
from pydantic import ValidationError
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from devpilot import __version__
from devpilot.agent import CodingAgent
from devpilot.azure_client import create_azure_client
from devpilot.config import get_settings

app = typer.Typer(
    name="devpilot",
    help="Your local AI software engineering assistant.",
    no_args_is_help=False,
    add_completion=True,
)
console = Console()


@app.callback(invoke_without_command=True)
def main(
    version: bool = typer.Option(False, "--version", help="Show DevPilot version."),
) -> None:
    if version:
        console.print(f"DevPilot {__version__}")
        raise typer.Exit()

    console.print(
        Panel.fit(
            "[bold cyan]DEVPILOT CLI[/bold cyan]\n"
            "[dim]Your AI Software Engineer · v0.1[/dim]",
            border_style="cyan",
        )
    )

    try:
        settings = get_settings()
        client = create_azure_client(settings)
    except ValidationError as exc:
        console.print("[bold red]Configuration is incomplete.[/bold red]")
        console.print(
            "Copy .env.example to .env and set "
            "AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, and "
            "AZURE_OPENAI_DEPLOYMENT."
        )
        console.print(f"[dim]{exc}[/dim]")
        raise typer.Exit(code=1) from exc

    agent = CodingAgent(client, settings.azure_openai_deployment)
    console.print(
        f"[dim]Azure deployment:[/dim] {settings.azure_openai_deployment}"
    )
    console.print("[dim]Type 'exit' or 'quit' to leave. Type 'clear' to reset chat.[/dim]\n")

    while True:
        try:
            prompt = Prompt.ask("[bold green]devpilot[/bold green]")
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Goodbye.[/dim]")
            break

        prompt = prompt.strip()
        if not prompt:
            continue
        if prompt.lower() in {"exit", "quit"}:
            console.print("[dim]Goodbye.[/dim]")
            break
        if prompt.lower() == "clear":
            agent.messages = agent.messages[:1]
            console.print("[dim]Conversation cleared.[/dim]")
            continue

        console.print()
        try:
            with console.status("[cyan]Thinking...[/cyan]", spinner="dots"):
                stream = agent.ask_streaming(prompt)
                first_chunk = next(stream, None)

            if first_chunk is None:
                console.print("[yellow]The model returned an empty response.[/yellow]")
                continue

            console.print("[bold cyan]DevPilot[/bold cyan]")
            console.print(first_chunk, end="")
            for piece in stream:
                console.print(piece, end="")
            console.print("\n")

        except AuthenticationError:
            console.print(
                "[bold red]Authentication failed.[/bold red] "
                "Check AZURE_OPENAI_API_KEY and the Azure resource."
            )
        except RateLimitError:
            console.print(
                "[bold yellow]Rate limit or quota exceeded.[/bold yellow] "
                "Check deployment capacity and Azure quota."
            )
        except BadRequestError as exc:
            console.print(f"[bold red]Azure rejected the request:[/bold red] {exc}")
        except APIConnectionError:
            console.print(
                "[bold red]Could not connect to Azure.[/bold red] "
                "Check the endpoint and network connection."
            )
        except APIStatusError as exc:
            console.print(
                f"[bold red]Azure API error ({exc.status_code}):[/bold red] {exc}"
            )
        except Exception as exc:
            console.print(f"[bold red]Unexpected error:[/bold red] {exc}")


if __name__ == "__main__":
    app()
