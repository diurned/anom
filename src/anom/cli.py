#!/usr/bin/env python3
# -*- coding: utf-8 -*-


lazy import os
lazy from anom.ner import anonymize

try:
    import typer
except ModuleNotFoundError as e:
    print(
        f"Mandatory dependencies are missing:\n{e}"
        "Please install them with python3 -m pip install --no-cache-dir --upgrade -r requirements.txt"
    )
    exit(1)
except ImportError as e:
    raise SystemExit(f"An error occurred while loading the dependencies!\nDetails:\n{e}")
except KeyboardInterrupt:
    exit(1)

app = typer.Typer(help="Anonymize documents using Open-Label Zero-Shot NER.")


@app.command(help="Anonymize a document")
def anom(
    path: str = typer.Option(
        None,
        "--path", "-p",
        help="path to the report to anonymize"
    ),
    template: str = typer.Option(
        None,
        "--template", "-t",
        help="path to the template of customs entities"
    ),
    output: str = typer.Option(
        None,
        "--output", "-o",
        help="path to the anonymized report"
    ),
) -> None:
    """..."""
    if os.path.exists(path) and os.path.isfile(path):
        result = anonymize(path=path, yaml_path=template)
        typer.echo(result, color=True)
    else:
        typer.echo("Path does not exists or is not a file.", err=True)
