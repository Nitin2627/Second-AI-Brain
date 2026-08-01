from pathlib import Path

import typer

from src.capture.detectors import CaptureError, detect_input
from src.capture.storage import store_capture

app = typer.Typer(invoke_without_command=True)


def _execute_capture(text: str | None = None, url: str | None = None, file: Path | None = None) -> None:
    capture_input = detect_input(text=text, url=url, file_path=file)
    result = store_capture(capture_input)
    typer.echo(f"Captured {capture_input.type} as {result.raw_path.name}")
    typer.echo(f"Metadata: {result.meta_path.name}")
    if result.text_sidecar_path:
        typer.echo(f"Text sidecar: {result.text_sidecar_path.name}")


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    text: str = typer.Argument(None, help="Text note to capture."),
    url: str = typer.Option(None, "--url", help="URL to capture."),
    file: Path = typer.Option(None, "--file", exists=False, file_okay=True, dir_okay=False, help="File path to capture."),
) -> None:
    if ctx.invoked_subcommand is not None:
        return

    try:
        _execute_capture(text=text, url=url, file=file)
    except CaptureError as exc:
        typer.echo(f"Error: {exc}")
        raise typer.Exit(code=1)
    except Exception as exc:
        typer.echo(f"Unexpected error: {exc}")
        raise typer.Exit(code=1)


@app.command("note")
def note(text: str = typer.Argument(..., help="Text note to capture.")) -> None:
    try:
        _execute_capture(text=text)
    except CaptureError as exc:
        typer.echo(f"Error: {exc}")
        raise typer.Exit(code=1)
    except Exception as exc:
        typer.echo(f"Unexpected error: {exc}")
        raise typer.Exit(code=1)


@app.command("url")
def url_cmd(url: str = typer.Argument(..., help="URL to capture.")) -> None:
    try:
        _execute_capture(url=url)
    except CaptureError as exc:
        typer.echo(f"Error: {exc}")
        raise typer.Exit(code=1)
    except Exception as exc:
        typer.echo(f"Unexpected error: {exc}")
        raise typer.Exit(code=1)


@app.command("file")
def file_cmd(file: Path = typer.Argument(..., exists=False, file_okay=True, dir_okay=False, help="File path to capture.")) -> None:
    try:
        _execute_capture(file=file)
    except CaptureError as exc:
        typer.echo(f"Error: {exc}")
        raise typer.Exit(code=1)
    except Exception as exc:
        typer.echo(f"Unexpected error: {exc}")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
