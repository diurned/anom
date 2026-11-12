<div align="center">
    <h1>an0m</h1>
    <p>Anonymize documents using Open-Label Zero-Shot NER.</p>
</div>

---

## What it does

`anom` reads a document and redacts sensitive entities
(domains, IPs, URLs, credentials, commands, people, organizations, …)
using zero-shot named-entity recognition. No training data needed, you just tell it what to look for with a taxonomy (a YAML file or the
built-in default).

Each detected entity is replaced with a numbered placeholder,
for example `internal.acme.com` becomes `[DOMAIN_1]`.

## Install

```bash
cd anom
uv tool install git+https://github.com/diurned/anom.git
```

## Usage

```bash
anom -p report.md -o report.sanitized.md
```

| Flag | Description |
|:----|:------------|
| `-p`, `--path` | Path to the Markdown report to anonymize. |
| `-t`, `--template` | Optional YAML file with custom entities. |
| `-o`, `--output` | Path to the anonymized report. |

The output file `<input-stem>.sanitized.md` is written next to the input.

## Example template

```yaml
model:
  name: fastino/gliner2.5-multi-v1
  threshold: 0.35

entities:
  DOMAIN:
    description: Internet domains and subdomains
    example: internal.acme.com
    replacement: DOMAIN
  IP:
    description: IP addresses
    example: 142.251.209.142
    replacement: IP
```
