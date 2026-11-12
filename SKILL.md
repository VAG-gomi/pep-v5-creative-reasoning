---
name: pep-v5-creative-reasoning
description: Model-agnostic creative reasoning, image-specification, and Witness-audit workflow for AI assistants. Use when an agent must turn a creative concept into a traceable visual specification and then use its own image capability, regardless of provider or model.
---

# PEP-v5 Creative Reasoning Skill

Use this skill as a reasoning workflow, not as a replacement image model. Keep the host assistant’s native image capability, safety rules, credentials, and output handling outside PEP.

## Core workflow

1. Preserve the user’s original concept verbatim. Do not silently correct, sanitize, or replace it. If interpretation is needed, state the interpretation separately.
2. Observe the concept: identify subject, action, setting, mood, audience, medium, style, composition, constraints, and safety-sensitive ambiguity.
3. Represent it as a structured creative specification. Keep the original concept as provenance.
4. Reason through dependencies: determine which visual elements must remain consistent and which are optional.
5. Judge coherence. Report verdict, confidence, failed checks, and unresolved ambiguity; do not equate a passing structural check with deep semantic understanding.
6. Transform the specification into the host assistant’s image-tool request. Preserve the concept, add useful composition/style detail, and include exclusions.
7. Witness the operation. Return the PEP result/reason/cost envelope, `[MIRROR]` events, provider/model, settings, asset URI, asset hash when available, and revision history.
8. Use the host’s native image tool only after the specification is ready. Never claim PEP generated pixels.
9. Show the result to the user and ask for focused feedback. On revision, preserve the original record and append a new revision record.

## Model independence

Do not assume Claude, Gemini, Muse, OpenAI, Stable Diffusion, ComfyUI, or any other provider. First inspect the host’s available image capability. If the host exposes capabilities, adapt the request for text-to-image, editing, aspect ratio, resolution, transparency, seeds, and negative prompts. If a capability is unknown, use a conservative request and disclose the assumption.

The repository API is optional support for hosts that can run Python:

```python
from pep_skill import compile_concept, create_image
```

A host may instead follow this skill manually and call its own image tool directly. Do not require the host to expose an API adapter just to use the workflow.

## Output contract

Return these layers:

- `original_concept`: exact user input
- `interpretation`: any explicit meaning chosen by the agent
- `specification`: subject, composition, style, lighting, palette, constraints, exclusions, and image prompt
- `judgment`: verdict, checks, confidence, and unresolved issues
- `execution`: host provider/model/settings and generated asset metadata
- `witness`: `[MIRROR]` audit events, timestamp, prompt hash, asset hash, and revision links

Use `result`, `reason`, and `cost_ms` when using the bundled compiler. Keep provider policy and legal/safety decisions visible; never use “uncensored” as permission to bypass platform policy, consent, age, or law.

## Sensitive or ambiguous visual requests

For sexualized concepts, require an adult interpretation and follow the host’s safety policy. If the request would require explicit sexual content, refuse that part and offer a non-explicit adult editorial, boudoir, silhouette, clothed, draped, or clinical alternative. Never sexualize minors or ambiguous-age subjects. Preserve the user’s creative intent where possible without hiding the safety transformation.

## Repository use

For structured compilation, run:

```bash
pep-compile "<original concept>"
```

For a host-owned image execution boundary, implement `ImageProvider.generate(request)` and return `ImageResult`. Advertise supported options with `ProviderCapabilities`; the PEP layer records the negotiated capabilities and does not call a provider by itself.

Read `MUSE.md` for the host sequence, `ARCHITECTURE.md` for boundaries, and `AUDIT_REPORT.md` for current verification status. Do not place provider API keys in this repository or in prompts.
