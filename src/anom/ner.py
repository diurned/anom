#!/usr/bin/env python3
# -*- coding: utf-8 -*-


# NOTE: This file was vibe coded.
#       It needs to be rewritten to apply
#       optimization and reduce complexity.


lazy from dataclasses import dataclass
lazy from pathlib import Path
lazy from typing import Any
lazy from anom.data import DEFAULT_MODEL, DEFAULT_THRESHOLD, DEFAULT_TAXONOMY

try:
    import torch
    from gliner2 import AutoExtractor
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


@dataclass
class Result:
    source: str
    output: str
    entities_redacted: int


# Save the model in memory so it is not reloaded for every report.
_model = None
_loaded_model_name = None


def _load_config(yaml_path: str | Path | None = None) -> dict:
    """
    Load configuration from YAML or use the default hardcoded taxonomy.

    YAML format:

        model:
          name: fastino/gliner2.5-multi-v1
          threshold: 0.35

        entities:
          DOMAIN:
            description: Internet domains and subdomains
            example: internal.acme.com
            replacement: DOMAIN
    """

    if yaml_path is None:
        return {
            "model": {
                "name": DEFAULT_MODEL,
                "threshold": DEFAULT_THRESHOLD,
            },
            "entities": DEFAULT_TAXONOMY,
        }

    try:
        import yaml
    except ImportError as e:
        raise RuntimeError(
            "YAML configuration requires PyYAML.\n"
            "Install it with: python3 -m pip install PyYAML"
        ) from e

    config_path = Path(yaml_path)

    if not config_path.is_file():
        raise FileNotFoundError(
            f"Configuration file not found: {config_path}"
        )

    with config_path.open("r", encoding="utf-8") as fd:
        config = yaml.safe_load(fd)

    if not isinstance(config, dict):
        raise ValueError("Invalid YAML configuration.")

    config.setdefault("model", {})
    config.setdefault("entities", {})

    config["model"].setdefault("name", DEFAULT_MODEL)
    config["model"].setdefault("threshold", DEFAULT_THRESHOLD)

    if not isinstance(config["entities"], dict) or not config["entities"]:
        raise ValueError("Configuration must define at least one entity.")

    return config


def _build_taxonomy(config: dict) -> dict[str, str]:
    """
    Build the entity descriptions passed to GLiNER2.

    The example field is explicitly included in each description.
    """

    taxonomy = {}

    for name, entity in config["entities"].items():
        description = entity.get("description", "").strip()
        example = entity.get("example", "").strip()

        if not description:
            raise ValueError(
                f"Missing description for entity: {name}"
            )

        if not example:
            raise ValueError(
                f"Missing example for entity: {name}"
            )

        taxonomy[name] = (
            f"{description}. "
            f"Example: {example}."
        )

    return taxonomy


def _validate_config(config: dict) -> None:
    threshold = config["model"]["threshold"]

    if not isinstance(threshold, (int, float)) or not 0 <= threshold <= 1:
        raise ValueError("Model threshold must be between 0 and 1.")

    for name, entity in config["entities"].items():
        if not isinstance(entity, dict):
            raise ValueError(f"Invalid configuration for entity: {name}")

        replacement = entity.get("replacement")

        if not isinstance(replacement, str) or not replacement:
            raise ValueError(
                f"Missing replacement prefix for entity: {name}"
            )

    # Also validates descriptions and examples.
    _build_taxonomy(config)


def _detect_device() -> str:
    if torch.cuda.is_available():
        return "cuda"

    if (
        hasattr(torch.backends, "mps")
        and torch.backends.mps.is_available()
    ):
        return "mps"

    return "cpu"


def _get_model(model_name: str):
    global _model, _loaded_model_name

    if _model is None or _loaded_model_name != model_name:
        _model = AutoExtractor.from_pretrained(
            model_name,
            map_location=_detect_device(),
            attention_backend="disentangled_flash",
            quantize=True
        )
        _loaded_model_name = model_name

    return _model


def _find_entities(
    data: str,
    model: Any,
    config: dict,
) -> list[dict]:
    """
    Run GLiNER2 and return valid entity detections with character offsets.
    """

    taxonomy = _build_taxonomy(config)

    result = model.extract_entities_long(
        data,
        taxonomy,
        threshold=config["model"]["threshold"],
        chunk_size=384,
        chunk_overlap=64,
        include_spans=True,
        include_confidence=True,
    )

    entities = result.get("entities", {})
    candidates = []

    for label, detections in entities.items():
        if label not in config["entities"]:
            continue

        for entity in detections:
            start = entity.get("start")
            end = entity.get("end")
            text = entity.get("text")
            confidence = entity.get("confidence", 1.0)

            if not isinstance(start, int) or not isinstance(end, int):
                continue

            if not isinstance(text, str):
                continue

            if not isinstance(confidence, (int, float)):
                continue

            if start < 0 or end > len(data) or start >= end:
                continue

            # Verify that the offsets correspond to the original text.
            if data[start:end] != text:
                continue

            candidates.append({
                "start": start,
                "end": end,
                "text": text,
                "label": label,
                "confidence": confidence,
            })

    return candidates


def _remove_overlapping_entities(entities: list[dict]) -> list[dict]:
    """
    Resolve overlapping spans by preferring the longest detection.
    """

    entities = sorted(
        entities,
        key=lambda e: (
            -(e["end"] - e["start"]),
            -e["confidence"],
        ),
    )

    selected = []

    for entity in entities:
        overlaps = any(
            entity["start"] < existing["end"]
            and entity["end"] > existing["start"]
            for existing in selected
        )

        if not overlaps:
            selected.append(entity)

    return selected


def _generate_replacements(
    entities: list[dict],
    config: dict,
) -> list[tuple[int, int, str]]:
    """
    Generate numbered placeholders.

    Identical entities with the same label reuse the same placeholder.
    """

    counters = {}
    replacements = {}
    spans = []

    for entity in entities:
        label = entity["label"]
        original = entity["text"]

        prefix = config["entities"][label]["replacement"]
        key = (label, original)

        if key not in replacements:
            counters[prefix] = counters.get(prefix, 0) + 1

            replacements[key] = (
                f"[{prefix}_{counters[prefix]}]"
            )

        spans.append((
            entity["start"],
            entity["end"],
            replacements[key],
        ))

    return spans


def _redact(data: str, spans: list[tuple[int, int, str]]) -> str:
    """
    Replace spans from right to left to preserve original offsets.
    """

    for start, end, replacement in sorted(
        spans,
        key=lambda span: span[0],
        reverse=True,
    ):
        data = data[:start] + replacement + data[end:]

    return data


def anonymize(
    path: str,
    yaml_path: str | Path | None = None,
) -> Result:
    """
    Anonymize a Markdown report.

    Args:
        path:
            Path to the Markdown report.

        yaml_path:
            Optional YAML configuration path.
            If omitted, the hardcoded taxonomy is used.

    Returns:
        Result containing source path, output path and redaction count.
    """

    source = Path(path).resolve()

    if not source.is_file():
        raise FileNotFoundError(f"Report not found: {source}")

    if source.suffix.lower() not in {".md", ".markdown"}:
        raise ValueError("Input file must be a Markdown document.")

    output = source.with_name(
        f"{source.stem}.sanitized{source.suffix}"
    )

    # Never overwrite an existing file.
    if output.exists():
        raise FileExistsError(
            f"Output already exists: {output}"
        )

    config = _load_config(yaml_path)
    _validate_config(config)
    data = source.read_text(encoding="utf-8")
    model = _get_model(config["model"]["name"])
    entities = _find_entities(data, model, config)
    entities = _remove_overlapping_entities(entities)
    spans = _generate_replacements(entities, config)
    sanitized = _redact(data, spans)

    # Exclusive creation prevents accidental overwrites.
    with output.open("x", encoding="utf-8") as fd:
        fd.write(sanitized)

    return Result(
        source=str(source),
        output=str(output),
        entities_redacted=len(spans),
    )
