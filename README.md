# PEP-v5 Muse Skill

A cloneable, dependency-light capability that compiles a creative concept into a structured, auditable visual specification for an agent such as Muse.

## What this repository is

This is the reusable PEP-v5 skill boundary. It preserves the original concept, runs the deterministic PEP pipeline, applies the Grandclass visual prompt bridge, performs coherence judgment, and returns a JSON envelope with `result`, `reason`, `cost_ms`, and `[MIRROR]` witness logs.

It is **not** an image model and does not create pixels. Muse or another authorized host must pass `result.specification.image_prompt` to its own image-generation tool, then record the returned asset metadata alongside this compilation result.

The image execution boundary is model-agnostic. Claude, Gemini, Muse, a local
model, ComfyUI, Stable Diffusion, or another assistant can supply a thin
`ImageProvider` adapter. Optional `ProviderCapabilities` let PEP adapt the
request to the host without rewriting the reasoning engine.

## Clone and run

```bash
git clone <repository-url>
cd pep-v5-muse-skill
python3 -m venv .venv
. .venv/bin/activate
pip install -e '.[test]'
pep-compile "An ancient moonlit elf guardian representing disciplined intelligence"
```

No API key is required. The package uses only the Python standard library.

## Agent contract

Input: a non-empty UTF-8 concept string, maximum 100,000 characters.

Output: JSON with:

- `result.concept` — original concept
- `result.specification.narrative` — PEP synthesis
- `result.specification.image_prompt` — visual prompt for the host image tool
- `result.judgment` — coherence verdict and confidence
- `witness.mirror` — `[MIRROR]` audit events
- `reason` and `cost_ms` — Grimware-style explanation and measured local cost

For automation:

```bash
printf '%s' 'A crystalline forest archivist' | pep-compile --no-runtime-state
```

## Production boundary

The repository is production-oriented as a deterministic compiler package, but image-provider integration, durable audit storage, authentication, rate limits, model metadata, and deployment are host responsibilities. Do not claim a generated image is PEP-produced unless the host records the provider, model, prompt, seed/settings, asset hash, and compilation output together.

See `MUSE.md`, `ARCHITECTURE.md`, and `schemas/compile-output.schema.json`.

## Verification

Run the repository tests with:

```bash
pytest -q
```

The package also supports a dependency-free API smoke test with system Python
and `PYTHONPATH=src`. See `AUDIT_REPORT.md` for the latest verification scope
and known limits.
