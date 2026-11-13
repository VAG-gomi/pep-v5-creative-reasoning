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

## Self-instructional management

A machine skill must run itself. The host agent must not need a human to tell it, step by step, which component to use next. Follow this section on every task, before answering.

### 1. Start here, every time

Read this SKILL.md first. Then read MUSE.md for the host sequence and ARCHITECTURE.md for the boundaries. Do not start from memory of an earlier run.

### 2. Choose one path, and state it

There are three paths. Pick one and name it in the work record:

- **A — Compiler path (default):** run the bundled Python compiler (`compile_concept`, or the `pep-compile` CLI). Use it when the host can run Python and the task is specification-only or image execution will follow.
- **B — Provider path:** use `create_image(concept, provider)` with an injected `ImageProvider`. Use it when the host owns an image provider and wants PEP to negotiate capabilities and record the execution.
- **C — Manual path:** follow the Core workflow by hand and call the host image tool directly. Use it only when Python cannot run or no provider adapter exists. State why path A or B was not possible.

### 3. Run the mandatory sequence, in order. Do not skip a step.

- Compile or reason the concept (path A, B, or C).
- Preserve the original concept verbatim; keep interpretation separate.
- Apply `negative_prompt` (or fold exclusions into the prompt when the provider does not support negative prompts — state which was done).
- Negotiate capabilities with `ProviderCapabilities` / `adapt_request` when on path A or B; record what the provider supports (text-to-image, negative prompt, seed, aspect ratio, resolution, transparency).
- Generate pixels only after the specification is ready, through the host image tool or provider. Never claim PEP generated the pixels.
- Validate the compilation output against `schemas/compile-output.schema.json` when the host can run Python.
- Record the result with `WitnessStore` (or state why durable Witness storage was not used): provider, model, settings, asset URI, asset SHA-256, timestamp, prompt hash, and revision link.

### 4. Component checklist — check every box before answering

A run is not complete until each applicable box is marked used, not applicable with a reason, or failed with a reason. Do not mark a component used if it was only read.

- [ ] `compile_concept` or `pep-compile` run
- [ ] `create_image` / `ImageProvider` used, or stated not applicable with a reason
- [ ] `ProviderCapabilities` negotiated, or stated not applicable with a reason
- [ ] Schema validation run, or stated not applicable with a reason
- [ ] `WitnessStore` record written, or stated not applicable with a reason
- [ ] Tests run (`pytest -q`), or stated not run with a reason
- [ ] Original concept preserved verbatim; interpretation kept separate
- [ ] Revision preserved (new revision appended, history not overwritten)

### 5. If a step fails, stop that path and state it

Do not silently fall back to another path. Record the failure, the path that failed, and the path taken instead. An invalid or empty concept is an error, not a silent correction: return the error and ask for a concept.

### 6. Self-check before answering

Before returning anything to the user, answer these three questions in the work record:

- Did I use the components this task required, or did I only read them?
- Is the original concept unchanged, with interpretation kept separate?
- Can another agent reproduce this run from the record alone (concept, path, provider, settings, asset hash, witness events)? If any answer is no, fix it before answering.

### 7. Revisions

Preserve the original result. A revision is a new record linked to the original, never an overwrite.

---

## How — coding laws (prompt engineering)

The section above says WHAT to do. This section says HOW to do it. The HOW is the long part, and that is how coding actually works. Every law below is copied from the actual code in this repo at HEAD 50a4e51, not invented. If the code changes, this section must change with it.

### Law 1 — Compile a concept (path A)

```python
from pep_skill import compile_concept
compiled = compile_concept(concept, include_runtime_state=True)
```

- `concept` must be a non-empty string, maximum 100,000 characters. Empty or over-limit raises `ValueError("concept must be a non-empty string")` / `ValueError("concept exceeds the 100000-character limit")`.
- Inside, in order: `ObservationStore()` → `RuntimeEngine(store)` → `runtime.run_cycle(concept.strip())` → `GrandclassPromptingBridge(state.narrative)` → `visual.build_prompt()`.
- If `state.narrative` is empty, the image prompt is the fixed template: `"Create a single cinematic still image based directly on the original concept.\n\nOriginal concept: {concept}\n\nPreserve the subject, emotional conflict, transformation, and symbolic meaning."`
- If narrative is non-empty, the image prompt is `f"Original concept: {concept}\n\nCompiled visual direction:\n{visual_prompt}"`.
- The negative prompt is always the fixed string: `"unreadable text, watermark, logo, duplicated subject, malformed anatomy"`.
- Return is always an envelope with keys `result`, `reason`, `cost_ms`, `witness`, `contract_version` (`"1.0.0"`). `result` holds `concept`, `specification` (`narrative`, `image_prompt`, `negative_prompt`, `constraints`, `execution_boundary`), `judgment`, and `runtime`. `witness.mirror` holds the six `[MIRROR]` lines. Do not invent other keys.

CLI form, same law:

```bash
pep-compile "<original concept>"
pep-compile --no-runtime-state "<original concept>"
printf '%s' 'A crystalline forest archivist' | pep-compile --no-runtime-state
```

- No concept (empty stdin) returns a JSON error on stderr and exit code 2. Do not treat exit 2 as a successful compilation.

### Law 2 — Execute with a provider (path B)

```python
from pep_skill import ImageResult, create_image

class MyProvider:
    provider_name = "my-authorized-provider"
    capabilities = {
        "provider": "my-authorized-provider",
        "model": "model-id",
        "text_to_image": True,
        "supports_negative_prompt": True,
        "supports_seed": False,
    }

    def generate(self, request):
        return ImageResult(
            provider=self.provider_name,
            model="model-id",
            asset_uri="https://example.invalid/asset.png",
            asset_sha256="...",
            metadata={"settings": {"size": "1024x1536"}},
        )

result = create_image("An adult cinematic character study", MyProvider())
```

- Inside `create_image(concept, provider)`, in order: `compile_concept(concept, include_runtime_state=False)` → `get_capabilities(provider)` → `adapt_request(spec["image_prompt"], spec["negative_prompt"], capabilities)` → build `ImageRequest(prompt, negative_prompt, concept, contract_version, capabilities.to_dict())` → `provider.generate(request)`.
- If `result.asset_uri` is empty, raise `ValueError("image provider returned an empty asset_uri")`. Do not return a record with an empty asset.
- The witness record is `make_witness_record(event="image.generated", payload={concept, prompt_sha256, provider, model, capabilities, asset_uri, asset_sha256, metadata})`, where `prompt_sha256 = hashlib.sha256(request.prompt.encode("utf-8")).hexdigest()`.
- `ImageProvider` is a Protocol: it needs only `provider_name` and a `generate(request)` method that returns `ImageResult`. Do not put API keys in the provider, in the prompt, or in this repository.

### Law 3 — Negotiate capabilities (do not guess them)

```python
from pep_skill import ProviderCapabilities, adapt_request, get_capabilities
capabilities = get_capabilities(provider)
prompt, negative_prompt = adapt_request(spec["image_prompt"], spec["negative_prompt"], capabilities)
```

- Defaults in `ProviderCapabilities`: `text_to_image=True`, `image_editing=False`, `transparent_background=False`, `maximum_resolution=None`, `supports_negative_prompt=True`, `supports_seed=False`, `supports_aspect_ratio=True`, `provider="unknown-provider"`, `model="unknown-model"`.
- `get_capabilities(provider)`: if `provider.capabilities()` is callable, use its return; else if `provider.capabilities` is an attribute, use it; else if it is `None`, return defaults with `provider=provider.provider_name` and `model=provider.model_name`. If it is a mapping, keep only fields that exist in `ProviderCapabilities`. Otherwise raise `TypeError("provider capabilities must be ProviderCapabilities, mapping, or omitted")`.
- `adapt_request(prompt, negative_prompt, capabilities)`: if `supports_negative_prompt` is True, return `(prompt, negative_prompt)` unchanged. If False and a negative prompt exists, return `(f"{prompt}\nAvoid: {negative_prompt}", "")`. If False and no negative prompt, return `(prompt, "")`. Never silently drop the exclusions.

### Law 4 — Record with WitnessStore (do not just print the mirror lines)

```python
from pep_skill import WitnessStore
store = WitnessStore("path/to/witness.jsonl")
record = store.append(event="image.generated", payload={...})
assert store.verify() is True
```

- `WitnessStore(path)` creates parent directories if needed. `append(event, payload)` chains `previous_hash` to the last record's `record_hash` (empty string for the first record), sets `timestamp` to UTC ISO format, and computes `record_hash = sha256(canonical({event, timestamp, payload, previous_hash}))`, where canonical is `json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))`.
- `store.read()` returns the records in order. `store.verify()` returns `True` only if every record's hash and `previous_hash` link check out; if it returns `False`, the chain is broken — state that, do not present the record as verified.
- The store is for local prototypes and single-user use. For multi-user production, replace it with authenticated durable storage — do not claim the local file is production storage.

### Law 5 — Validate and test (do not claim what was not run)

- Validate the compilation output against `schemas/compile-output.schema.json` when Python can run. State the validation result; do not claim a schema check passed if it was not run.
- Run the repo tests with `pytest -q` (install with `pip install -e '.[test]'`). State the test result; do not claim tests passed if they were not run.
- The package uses only the Python standard library. Install with `python3 -m venv .venv && . .venv/bin/activate && pip install -e '.[test]'`. No API key is required.

---

## Language laws — treat human language as very logical and grammatical

Coding laws are not only Python code. They are also language laws. Prompt engineering exists because human language has to be treated as very logical and grammatical, like code, otherwise the model has to guess. That is why prompt engineering exists in different forms. Each form is a different way to make human language logical.

### Law 6 — Language is a connection

Human language in a prompt is a connection, not a bag of words. One word links to the next word, one sentence links to the next sentence, one step links to the next step. If a link is missing or ambiguous, the whole chain breaks.

Example from our own tests: in the small prompt "Create an anime girl image in pineapple japanese animation Studio style", the word "pineapple" had no link to what it meant — theme, colour, or studio — so it had to be guessed. A guessed link is not a connection.

### Law 7 — Write prompts in a very logical and instructional format

The format for a prompt that must be followed exactly is the IGT-001 format. IGT-001 ("ISLAND FIELD STATION", Benchmark ID IGT-001, Version 1.0) is written in a very logical and instructional format, not as a story:

1. Headings in logical order: scene first, then objects, then spatial relationships, then labels and arrows, then visual direction, then typography, then restrictions, then final output.
2. Numbered lists with exact quantities: "Exactly three solar panels", "Exactly one wind turbine", "Exactly one rectangular, single-storey research laboratory" — never "some panels" or "a few buildings".
3. One instruction per line, in subject–verb–object order: "The laboratory must occupy the centre." "The solar panels must be to its left." "The greenhouse must be attached to its right."
4. Spatial links, not just names: every object is placed relative to another object ("behind the greenhouse", "beside the laboratory entrance", "from the lower-left coastline into the sea"), and the walkway must connect the pier to the laboratory entrance.
5. Labels as exact strings, each once: SOLAR ARRAY, FIELD LAB, WIND TURBINE, GREENHOUSE, WATER TANK, WATER FILTER, LANDING PIER — with clean, thin leader lines, no overlap, no invented labels.
6. Arrows as directed connections, with source and destination named: blue water arrows roof gutter → filtration unit → rainwater tank; green energy arrow solar array → laboratory. Direction is part of the instruction, not decoration.
7. Strict restrictions as "Do not…" lines: do not add extra people, buildings, boats, turbines, panels; do not duplicate any required object; do not omit any required object; do not invent additional labels; do not introduce unrelated text; do not add watermarks, logos or signatures; do not crop any important structure.
8. Final output stated once, with format: "One complete, high-resolution, landscape 4:3 illustration."
9. Rules and checks written with the prompt, not after it: rules R1–R10, evaluation categories out of 100, testing protocol steps 1–9. Every instruction has a check that can test it.

A prompt in this format can be checked line by line. A broken link can be named: in the IGT-001 first run (85/100, Strong), "WATER FLOW" appeared three times instead of once, and one water arrow ran tank → filter, the opposite of roof → filter → tank. The connection broke, so the score broke.

### Law 8 — Know the form you are using

Prompt engineering exists in different forms because the form changes what the machine does:

- **Logical instructional form (IGT-001):** numbered exact quantities, spatial links, do-not restrictions, rules and checks. Best when exact counts, positions, labels, and directions must be followed. It got all 9 objects right in IGT-001, but the text came out garbled in part.
- **Cinematic template form (PEP):** "Create a single cinematic still image based directly on the original concept… Preserve the subject, emotional conflict, transformation, and symbolic meaning." Best for illustration concepts (angel, anime girl). It gave cleaner text in the PEP IGT-001 run (89/100), but it lost the FIELD LAB label — picture first, exact labels second.
- **Short concept form:** one sentence, e.g. "Create an anime girl image in pineapple japanese animation Studio style." Best for a quick illustration idea. It leaves the most links undefined, so the most has to be guessed.

Name the form before using it. Do not use the cinematic template form when the task needs the logical instructional form, and do not use the short concept form when exact quantities must be followed.

### Law 9 — The prompt is code

The prompt is not prose around the code. The prompt IS the code that drives the image tool: `result.specification.image_prompt` is the starting prompt, `negative_prompt` is the exclusion list, and the concept is the provenance.

- Never change the original concept inside the prompt. If interpretation is needed, add it as a separate specification layer after the concept, and label it as interpretation.
- Never claim PEP generated the pixels. The prompt engineering law is: PEP writes the specification, the host image tool writes the pixels, and the Witness record links the two.

---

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
