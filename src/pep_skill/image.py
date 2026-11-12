"""Provider-neutral image execution boundary for Muse hosts.

PEP creates the specification. The host supplies an image provider implementing
``ImageProvider``. This module records the request/result relationship without
owning provider credentials or network behavior.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Dict, Mapping, Protocol
import hashlib
import time

from .compiler import compile_concept
from .capabilities import ProviderCapabilities, adapt_request, get_capabilities
from .witness import WitnessRecord, make_witness_record


@dataclass(frozen=True)
class ImageRequest:
    prompt: str
    negative_prompt: str
    concept: str
    contract_version: str
    capabilities: Mapping[str, Any] | None = None


@dataclass(frozen=True)
class ImageResult:
    provider: str
    model: str
    asset_uri: str
    asset_sha256: str | None = None
    metadata: Mapping[str, Any] | None = None


class ImageProvider(Protocol):
    """Minimal host-owned image provider contract."""

    provider_name: str

    def generate(self, request: ImageRequest) -> ImageResult:
        """Generate an image and return provenance metadata."""
        ...


def create_image(concept: str, provider: ImageProvider) -> Dict[str, Any]:
    """Compile a concept, invoke an injected provider, and return an audit envelope."""
    started = time.perf_counter()
    compiled = compile_concept(concept, include_runtime_state=False)
    spec = compiled["result"]["specification"]
    capabilities = get_capabilities(provider)
    prompt, negative_prompt = adapt_request(
        spec["image_prompt"], spec["negative_prompt"], capabilities
    )
    request = ImageRequest(
        prompt=prompt,
        negative_prompt=negative_prompt,
        concept=compiled["result"]["concept"],
        contract_version=compiled["contract_version"],
        capabilities=capabilities.to_dict(),
    )
    result = provider.generate(request)
    if not result.asset_uri:
        raise ValueError("image provider returned an empty asset_uri")

    witness = make_witness_record(
        event="image.generated",
        payload={
            "concept": request.concept,
            "prompt_sha256": hashlib.sha256(request.prompt.encode("utf-8")).hexdigest(),
            "provider": result.provider,
            "model": result.model,
            "capabilities": capabilities.to_dict(),
            "asset_uri": result.asset_uri,
            "asset_sha256": result.asset_sha256,
            "metadata": dict(result.metadata or {}),
        },
    )
    return {
        "result": {
            "compilation": compiled,
            "image_request": asdict(request),
            "image_result": asdict(result),
            "provider_capabilities": capabilities.to_dict(),
        },
        "reason": "Compiled with PEP-v5 and executed by the injected host image provider",
        "cost_ms": round((time.perf_counter() - started) * 1000, 3),
        "witness": witness.to_dict(),
        "contract_version": "1.0.0",
    }
