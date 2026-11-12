# Architecture

```text
Concept
  -> Observe / provenance
  -> Represent / observation graph
  -> Reason / synthesis
  -> Judge / coherence verdict
  -> Transform / visual specification
  -> Witness / mirror log and contract envelope
  -> Capability negotiation
  -> ImageProvider.generate (host-owned execution boundary)
  -> Asset metadata + Witness hash-chain record
```

The PEP engine is deterministic for a fixed input and code version. It has no
network dependency and no credential handling. The public APIs are
`pep_skill.compile_concept(concept)` for specification-only work and
`pep_skill.create_image(concept, provider)` for provider-injected execution.
The CLI is `pep-compile`.

`ImageProvider` is a Protocol, so Muse or another host can inject an image
service without changing PEP. `WitnessStore` writes append-only JSONL records
with a SHA-256 previous-record link. It is suitable for local prototypes and
single-user deployments; a multi-user host must replace it with authenticated,
durable tenant-scoped storage.

`ProviderCapabilities` is optional. A host can advertise its provider, model,
resolution, seed support, aspect-ratio support, transparency support, and
negative-prompt support as a dataclass, mapping, or method result. PEP adapts
optional request features while preserving the original concept and records
the negotiated capabilities in the result and Witness payload.

## Failure behavior

Invalid or empty concepts return a non-zero CLI status and a JSON error on
stderr. Provider failures are returned by the host integration and must not
silently alter the PEP compilation record.
