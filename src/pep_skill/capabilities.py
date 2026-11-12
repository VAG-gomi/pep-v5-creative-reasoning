"""Model-agnostic image capability negotiation.

Hosts can expose a ``ProviderCapabilities`` value or a ``capabilities()``
method. Unknown capabilities are handled conservatively and are never treated
as permission to bypass provider policy.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Mapping


@dataclass(frozen=True)
class ProviderCapabilities:
    text_to_image: bool = True
    image_editing: bool = False
    transparent_background: bool = False
    maximum_resolution: str | None = None
    supports_negative_prompt: bool = True
    supports_seed: bool = False
    supports_aspect_ratio: bool = True
    provider: str = "unknown-provider"
    model: str = "unknown-model"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def get_capabilities(provider: Any) -> ProviderCapabilities:
    """Read capabilities from a provider without requiring a specific SDK."""
    value = provider.capabilities() if callable(getattr(provider, "capabilities", None)) else getattr(provider, "capabilities", None)
    if value is None:
        return ProviderCapabilities(
            provider=str(getattr(provider, "provider_name", "unknown-provider")),
            model=str(getattr(provider, "model_name", "unknown-model")),
        )
    if isinstance(value, ProviderCapabilities):
        return value
    if isinstance(value, Mapping):
        fields = {field: value[field] for field in ProviderCapabilities.__dataclass_fields__ if field in value}
        return ProviderCapabilities(**fields)
    raise TypeError("provider capabilities must be ProviderCapabilities, mapping, or omitted")


def adapt_request(prompt: str, negative_prompt: str, capabilities: ProviderCapabilities) -> tuple[str, str]:
    """Adapt optional prompt features without changing the original concept."""
    if capabilities.supports_negative_prompt:
        return prompt, negative_prompt
    if negative_prompt:
        return f"{prompt}\nAvoid: {negative_prompt}", ""
    return prompt, ""
