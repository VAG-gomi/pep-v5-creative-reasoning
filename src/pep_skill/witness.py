"""Small durable Witness record and hash-chain store.

This is a local persistence adapter, not a hosted multi-user database. Hosts can
replace ``WitnessStore`` with their own authenticated storage implementation.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, Iterable


@dataclass(frozen=True)
class WitnessRecord:
    event: str
    timestamp: str
    payload: Dict[str, Any]
    previous_hash: str
    record_hash: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _record_hash(event: str, timestamp: str, payload: Dict[str, Any], previous_hash: str) -> str:
    body = {
        "event": event,
        "timestamp": timestamp,
        "payload": payload,
        "previous_hash": previous_hash,
    }
    return hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()


def make_witness_record(event: str, payload: Dict[str, Any], previous_hash: str = "") -> WitnessRecord:
    timestamp = datetime.now(timezone.utc).isoformat()
    record_hash = _record_hash(event, timestamp, payload, previous_hash)
    return WitnessRecord(
        event=event,
        timestamp=timestamp,
        payload=payload,
        previous_hash=previous_hash,
        record_hash=record_hash,
    )


class WitnessStore:
    """Append-only JSONL Witness store with tamper-evident record links."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _records(self) -> list[WitnessRecord]:
        if not self.path.exists():
            return []
        records: list[WitnessRecord] = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                records.append(WitnessRecord(**json.loads(line)))
        return records

    def append(self, event: str, payload: Dict[str, Any]) -> WitnessRecord:
        records = self._records()
        previous_hash = records[-1].record_hash if records else ""
        record = make_witness_record(event, payload, previous_hash)
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(_canonical(record.to_dict()) + "\n")
        return record

    def read(self) -> list[WitnessRecord]:
        return self._records()

    def verify(self) -> bool:
        previous_hash = ""
        for record in self._records():
            expected_hash = _record_hash(record.event, record.timestamp, record.payload, previous_hash)
            if expected_hash != record.record_hash or record.previous_hash != previous_hash:
                return False
            previous_hash = record.record_hash
        return True
