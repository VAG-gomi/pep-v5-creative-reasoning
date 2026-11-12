"""Stable public contract for Muse and other agent hosts.

PEP-v5 compiles a concept into an auditable creative specification. It does not
call an image model or write image pixels; the host agent owns that capability.
"""
from __future__ import annotations

import json
import time
from dataclasses import asdict, is_dataclass
from typing import Any, Dict, Optional

from .engine.pep_v5_phase_0_void import ObservationStore
from .engine.pep_v5_phases_5_to_8_complete import RuntimeEngine
from .engine.grandclass_prompting_bridge import GrandclassPromptingBridge


def _jsonable(value: Any) -> Any:
    if is_dataclass(value):
        return {k: _jsonable(v) for k, v in asdict(value).items()}
    if hasattr(value, "value"):
        return value.value
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if hasattr(value, "__dict__"):
        return {str(k): _jsonable(v) for k, v in vars(value).items()}
    return value


def compile_concept(concept: str, *, include_runtime_state: bool = True) -> Dict[str, Any]:
    """Compile one concept into a Muse-ready image specification.

    Returns a Grimware-style envelope with ``result``, ``reason``, and ``cost``.
    The result includes the original concept, PEP narrative, coherence judgment,
    visual prompt, constraints, and a Witness-compatible mirror log.
    """
    started = time.perf_counter()
    if not isinstance(concept, str) or not concept.strip():
        raise ValueError("concept must be a non-empty string")
    if len(concept) > 100_000:
        raise ValueError("concept exceeds the 100000-character limit")

    store = ObservationStore()
    runtime = RuntimeEngine(store)
    state = runtime.run_cycle(concept.strip())
    visual = GrandclassPromptingBridge(state.narrative)
    visual_prompt = visual.build_prompt()
    if not state.narrative.strip():
        visual_prompt = (
            "Create a single cinematic still image based directly on the original concept.\n\n"
            f"Original concept: {concept.strip()}\n\n"
            "Preserve the subject, emotional conflict, transformation, and symbolic meaning."
        )
    else:
        visual_prompt = (
            f"Original concept: {concept.strip()}\n\n"
            f"Compiled visual direction:\n{visual_prompt}"
        )
    judgment = state.judgment

    result: Dict[str, Any] = {
        "concept": concept,
        "specification": {
            "narrative": state.narrative,
            "image_prompt": visual_prompt,
            "negative_prompt": "unreadable text, watermark, logo, duplicated subject, malformed anatomy",
            "constraints": [
                "Preserve the original concept and provenance",
                "Make the visual result traceable to the compiled narrative",
                "Return the generated asset and model metadata to the host agent",
            ],
            "execution_boundary": "Muse or an authorized image provider generates pixels; PEP-v5 does not.",
        },
        "judgment": _jsonable(judgment),
        "runtime": {
            "cycle_count": state.cycle_count,
            "observations_count": len(state.store),
            "edges_count": len(state.graph),
            "causal_flow": state.causal_flow,
        },
    }
    if include_runtime_state:
        result["runtime_state"] = _jsonable(state)

    elapsed_ms = round((time.perf_counter() - started) * 1000, 3)
    mirror = [
        "[MIRROR] observe: preserved original concept",
        "[MIRROR] represent: built observation graph",
        "[MIRROR] reason: synthesized narrative and visual mapping",
        f"[MIRROR] judge: {judgment.verdict.value} confidence={judgment.confidence:.3f}",
        "[MIRROR] transform: emitted image specification, not pixels",
        "[MIRROR] witness: returned provenance and execution boundary",
    ]
    return {
        "result": result,
        "reason": "Compiled concept through PEP-v5 into a Muse-ready visual specification",
        "cost_ms": elapsed_ms,
        "witness": {"mirror": mirror, "auditable": True},
        "contract_version": "1.0.0",
    }


def compile_concept_json(concept: str) -> str:
    return json.dumps(compile_concept(concept), indent=2, ensure_ascii=False)
