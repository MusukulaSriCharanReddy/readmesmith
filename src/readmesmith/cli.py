"""The `readmesmith` command line interface."""

import json
from pathlib import Path

import typer

from readmesmith import __version__
from readmesmith.generator import generate_readme, prepare_prompt
from readmesmith.providers import PROVIDERS, ProviderError
from readmesmith.scanner import scan as scan_project
from readmesmith.templates import list_templates

app = typer.Typer(
    help="Point readmesmith at a repo and get a README.md written for you.",
    no_args_is_help=True,
    add_completion=False,
)


def _version(value: bool) -> None:
    if value:
        typer.echo(f"readmesmith {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool | None = typer.Option(
        None, "--version", "-V", callback=_version, is_eager=True, help="Show the version."
    ),
) -> None:
    pass


@app.command()
def generate(
    path: Path = typer.Argument(Path("."), help="The project folder to document."),
    provider: str = typer.Option(
        "offline", "--provider", "-p", help=f"LLM provider: {', '.join(PROVIDERS)}."
    ),
    model: str | None = typer.Option(None, "--model", "-m", help="Model name to use."),
    template: str = typer.Option(
        "default", "--template", "-t", help="Template name, or a path to your own .md file."
    ),
    output: Path | None = typer.Option(
        None, "--output", "-o", help="Where to write the README. Defaults to PATH/README.md."
    ),
    force: bool = typer.Option(False, "--force", "-f", help="Overwrite an existing README."),
    stdout: bool = typer.Option(False, "--stdout", help="Print the README instead of saving it."),
    show_prompt: bool = typer.Option(
        False, "--show-prompt", help="Print the rendered prompt without calling a provider."
    ),
) -> None:
    """Generate a README.md for a project."""
    target = output or path / "README.md"
    if not (show_prompt or stdout or force) and target.exists():
        typer.secho(f"{target} already exists. Use --force to overwrite it.", fg="yellow", err=True)
        raise typer.Exit(1)

    try:
        if show_prompt:
            prompt, _ = prepare_prompt(str(path), template)
            typer.echo(prompt, nl=False)
            return
        typer.secho(f"Scanning {path.resolve()} with the '{provider}' provider...", err=True)
        text, _ = generate_readme(str(path), provider=provider, model=model, template=template)
    except (ValueError, NotADirectoryError, ProviderError) as err:
        typer.secho(f"Error: {err}", fg="red", err=True)
        raise typer.Exit(1) from err

    if stdout:
        typer.echo(text, nl=False)
    else:
        target.write_text(text, encoding="utf-8")
        typer.secho(f"Wrote {target}", fg="green", err=True)


@app.command()
def scan(
    path: Path = typer.Argument(Path("."), help="The project folder to scan."),
    as_json: bool = typer.Option(False, "--json", help="Print the results as JSON."),
) -> None:
    """Show what readmesmith detects in a project, without calling any AI."""
    try:
        info = scan_project(path)
    except NotADirectoryError as err:
        typer.secho(f"Error: {err}", fg="red", err=True)
        raise typer.Exit(1) from err

    if as_json:
        typer.echo(json.dumps(info.to_dict(), indent=2))
        return
    typer.echo(f"Project:       {info.name}")
    typer.echo(f"Main language: {info.main_language or 'unknown'}")
    typer.echo(f"Languages:     {', '.join(info.languages) or 'none'}")
    typer.echo(f"Dependencies:  {', '.join(info.dependencies) or 'none'}")
    typer.echo(f"Entry points:  {', '.join(info.entry_points) or 'none'}")
    typer.echo(f"Has tests:     {'yes' if info.has_tests else 'no'}")
    typer.echo(f"License:       {info.license_file or 'none'}")
    typer.echo(f"Files:         {info.file_count}")
    typer.echo("")
    typer.echo(info.tree)


@app.command()
def templates() -> None:
    """List the built-in templates."""
    for tpl in list_templates():
        typer.echo(f"{tpl.name:<12} {tpl.description}")


@app.command()
def providers() -> None:
    """List the LLM providers and the API key each one needs."""
    for name, cls in PROVIDERS.items():
        key = cls.api_key_env or "no key needed"
        typer.echo(f"{name:<10} default model: {cls.default_model:<20} {key}")


if __name__ == "__main__":
    app()
