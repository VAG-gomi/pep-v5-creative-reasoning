import json
import subprocess
import sys
from pathlib import Path
ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pep_skill import (
    ImageResult,
    ProviderCapabilities,
    WitnessStore,
    compile_concept,
    create_image,
)


def test_compile_contract():
    output = compile_concept(
        "A moonlit elf archivist guarding a library of lost memories",
        include_runtime_state=False,
    )
    assert output["contract_version"] == "1.0.0"
    assert output["result"]["concept"].startswith("A moonlit")
    assert output["result"]["specification"]["image_prompt"]
    assert output["witness"]["auditable"] is True
    assert all(item.startswith("[MIRROR]") for item in output["witness"]["mirror"])


def test_full_runtime_state_is_json_serializable():
    output = compile_concept("A disciplined intelligence compass", include_runtime_state=True)
    json.dumps(output)
    assert output["result"]["runtime_state"]["cycle_count"] == 1


def test_unicode_input_is_preserved():
    concept = "Élan 🎨 角色 with provenance"
    output = compile_concept(concept, include_runtime_state=False)
    assert output["result"]["concept"] == concept
    assert concept in output["result"]["specification"]["image_prompt"]


def test_invalid_input_rejected():
    for concept in ("", "   ", "x" * 100001):
        try:
            compile_concept(concept)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid concept was accepted")


def test_cli_emits_json_and_nonzero_on_invalid_input():
    env = {"PYTHONPATH": str(ROOT / "src")}
    valid = subprocess.run(
        [sys.executable, "-m", "pep_skill.cli", "--no-runtime-state", "CLI smoke concept"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert valid.returncode == 0
    assert json.loads(valid.stdout)["contract_version"] == "1.0.0"

    invalid = subprocess.run(
        [sys.executable, "-m", "pep_skill.cli"],
        input="   ",
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert invalid.returncode == 2
    assert "non-empty" in invalid.stderr


class FakeProvider:
    provider_name = "test-provider"
    capabilities = ProviderCapabilities(
        provider="test-provider",
        model="test-model",
        supports_negative_prompt=True,
        supports_seed=True,
    )

    def generate(self, request):
        assert request.prompt
        assert request.concept == "provider boundary test"
        return ImageResult(
            provider=self.provider_name,
            model="test-model",
            asset_uri="memory://asset-1",
            asset_sha256="a" * 64,
            metadata={"seed": 7},
        )


def test_image_provider_boundary_and_witness(tmp_path):
    output = create_image("provider boundary test", FakeProvider())
    assert output["result"]["image_result"]["provider"] == "test-provider"
    assert output["result"]["provider_capabilities"]["supports_seed"] is True
    assert output["witness"]["event"] == "image.generated"

    store = WitnessStore(tmp_path / "witness.jsonl")
    store.append("concept.compiled", {"concept": "provider boundary test"})
    store.append("image.generated", {"asset_uri": "memory://asset-1"})
    assert store.verify() is True

    lines = (tmp_path / "witness.jsonl").read_text(encoding="utf-8").splitlines()
    lines[0] = lines[0].replace("provider boundary test", "tampered concept")
    (tmp_path / "witness.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    assert store.verify() is False


def test_provider_without_negative_prompt_support_is_adapted():
    class LimitedProvider(FakeProvider):
        capabilities = ProviderCapabilities(
            provider="limited-provider",
            model="limited-model",
            supports_negative_prompt=False,
        )

        def generate(self, request):
            assert request.negative_prompt == ""
            assert "Avoid:" in request.prompt
            return ImageResult(
                provider="limited-provider",
                model="limited-model",
                asset_uri="memory://limited",
            )

    output = create_image("limited capability test", LimitedProvider())
    assert output["result"]["provider_capabilities"]["supports_negative_prompt"] is False
