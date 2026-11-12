# Muse Integration Contract

Muse may clone this repository and invoke the `pep-compile` command, import
`pep_skill.compile_concept`, or inject an authorized provider into
`pep_skill.create_image`.

## Required sequence

1. Call PEP with the user's original concept.
2. Preserve the returned JSON unchanged as the compilation record.
3. Use `result.specification.image_prompt` as the starting prompt for the authorized image tool.
4. Apply `negative_prompt` and host safety policies.
5. Store the image provider, model, settings, output URI, SHA-256, and timestamp next to the PEP record. The included `WitnessStore` provides a small local JSONL/hash-chain adapter for prototypes and single-user deployments.
6. Return both the asset and the explanation/audit record to the user.

## Provider API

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

The host may instead expose a `ProviderCapabilities` object or a
`capabilities()` method. PEP negotiates optional features such as negative
prompts, seeds, transparent backgrounds, aspect ratios, and resolution limits.
If a provider does not support negative prompts, PEP folds the exclusions into
the main prompt rather than failing or silently dropping them. Provider policy
is never bypassed.

This makes the core model-agnostic: Claude, Gemini, Muse, a local model,
ComfyUI, Stable Diffusion, or another assistant only needs a thin adapter that
returns `ImageResult`.

For multi-user production, replace `WitnessStore` with authenticated durable
storage and bind every record to the host user/tenant identity.

Do not put API keys in this repository or in the PEP input. Do not silently replace the original concept. Do not describe PEP as the image model; it is the reasoning/specification layer.
