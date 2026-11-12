"""
STEP 1 — The Ingestion Engine (The Senses)
Converts raw input from the world into Observation cells.

This is the engine's sensory membrane. It receives chaos and converts it into structure.
"""

from dataclasses import dataclass
from typing import Tuple, List, Dict, Optional, Union
import json
import re
from datetime import datetime

# Import Phase 0 components
from .pep_v5_phase_0_void import Observation, ObservationStore, phase_tag


# ============================================================================
# INGESTION ENGINE — The Sensory Membrane
# ============================================================================

class IngestionEngine:
    """
    Converts raw input from various sources into Observation cells.
    
    Supported sources:
    - user: Direct user input
    - file: File content
    - sensor: Physical sensor readings
    - timer: Timing events
    - network: Network responses
    - system: System events
    """

    def __init__(self, store: ObservationStore):
        self.store = store
        self.log: List[Dict] = []

    def ingest(self, raw_input: Union[str, dict, list], source: str = "user") -> List[Observation]:
        """
        Ingest raw input from any source and convert to Observations.
        
        Args:
            raw_input: String, dict, list, or tuple
            source: Source identifier (user, file, sensor, timer, network, system)
        
        Returns:
            List of Observation objects
        """
        observations = []

        # Handle string input
        if isinstance(raw_input, str):
            obs = self._ingest_text(raw_input, source)
            if obs:
                observations.append(obs)

        # Handle dict input (structured data)
        elif isinstance(raw_input, dict):
            observations.extend(self._ingest_dict(raw_input, source))

        # Handle list input (batch)
        elif isinstance(raw_input, list):
            for item in raw_input:
                if isinstance(item, str):
                    obs = self._ingest_text(item, source)
                    if obs:
                        observations.append(obs)
                elif isinstance(item, tuple) and len(item) == 2:
                    # (source, text) tuple
                    obs = self._ingest_text(item[1], item[0])
                    if obs:
                        observations.append(obs)
                elif isinstance(item, dict):
                    observations.extend(self._ingest_dict(item, source))

        # Add to store and log
        for obs in observations:
            self.store.add(obs)
            self.log.append({
                "timestamp": datetime.now().isoformat(),
                "source": source,
                "raw": raw_input if isinstance(raw_input, str) else str(raw_input)[:100],
                "observation_id": obs.id,
                "tags": obs.tags,
            })

        return observations

    def _ingest_text(self, text: str, source: str) -> Optional[Observation]:
        """Ingest plain text and auto-tag it."""
        # Normalize: strip whitespace, add punctuation if missing
        text = text.strip()
        if not text:
            return None
        if not text.endswith((".", "!", "?")):
            text += "."

        # Truncate to 500 chars
        if len(text) > 500:
            text = text[:497] + "..."

        # Auto-tag
        obs = phase_tag(text, next_id=self.store.get_next_id())

        # Add source tag
        tags = list(obs.tags)
        tags.append(source)
        obs = Observation(id=obs.id, text=obs.text, tags=tuple(tags), level=obs.level)

        return obs

    def _ingest_dict(self, data: dict, source: str) -> List[Observation]:
        """Ingest structured dict (e.g., API response)."""
        observations = []

        # Extract key-value pairs as observations
        for key, value in data.items():
            text = f"{key}: {value}"
            obs = self._ingest_text(text, source)
            if obs:
                observations.append(obs)

        return observations

    def ingest_sensor(self, sensor_type: str, value: float, unit: str) -> List[Observation]:
        """
        Ingest sensor reading.
        
        Args:
            sensor_type: Type of sensor (temperature, pressure, etc.)
            value: Numeric reading
            unit: Unit of measurement
        
        Returns:
            List with one Observation
        """
        text = f"Sensor {sensor_type} reading: {value} {unit}"
        obs = self._ingest_text(text, "sensor")
        if obs:
            tags = list(obs.tags)
            tags.append(sensor_type)
            obs = Observation(id=obs.id, text=obs.text, tags=tuple(tags), level=obs.level)
            self.store.add(obs)
            self.log.append({
                "timestamp": datetime.now().isoformat(),
                "source": "sensor",
                "raw": f"{sensor_type}={value}{unit}",
                "observation_id": obs.id,
                "tags": obs.tags,
            })
            return [obs]
        return []

    def ingest_timer(self, timer_name: str, elapsed_ms: float) -> List[Observation]:
        """
        Ingest timing event.
        
        Args:
            timer_name: Name of the timer
            elapsed_ms: Elapsed time in milliseconds
        
        Returns:
            List with one Observation
        """
        text = f"Timer {timer_name} elapsed: {elapsed_ms}ms"
        obs = self._ingest_text(text, "timer")
        if obs:
            tags = list(obs.tags)
            tags.append(timer_name)
            obs = Observation(id=obs.id, text=obs.text, tags=tuple(tags), level=obs.level)
            self.store.add(obs)
            self.log.append({
                "timestamp": datetime.now().isoformat(),
                "source": "timer",
                "raw": f"{timer_name}={elapsed_ms}ms",
                "observation_id": obs.id,
                "tags": obs.tags,
            })
            return [obs]
        return []

    def ingest_network(self, status_code: int, endpoint: str, message: str = "") -> List[Observation]:
        """
        Ingest network response.
        
        Args:
            status_code: HTTP status code
            endpoint: API endpoint
            message: Response message
        
        Returns:
            List with one Observation
        """
        text = f"Network {status_code} from {endpoint}: {message}"
        obs = self._ingest_text(text, "network")
        if obs:
            tags = list(obs.tags)
            tags.append(f"http_{status_code}")
            obs = Observation(id=obs.id, text=obs.text, tags=tuple(tags), level=obs.level)
            self.store.add(obs)
            self.log.append({
                "timestamp": datetime.now().isoformat(),
                "source": "network",
                "raw": f"{status_code} {endpoint}",
                "observation_id": obs.id,
                "tags": obs.tags,
            })
            return [obs]
        return []

    def ingest_file(self, filepath: str) -> List[Observation]:
        """
        Ingest file content line by line.
        
        Args:
            filepath: Path to file
        
        Returns:
            List of Observations
        """
        observations = []
        try:
            with open(filepath, 'r') as f:
                for line in f:
                    obs = self._ingest_text(line, "file")
                    if obs:
                        observations.append(obs)
                        self.store.add(obs)
        except FileNotFoundError:
            print(f"File not found: {filepath}")
        return observations

    def get_log(self) -> List[Dict]:
        """Return the ingestion log."""
        return self.log

    def clear_log(self):
        """Clear the ingestion log."""
        self.log = []


# ============================================================================
# SELF-TEST
# ============================================================================

def self_test() -> bool:
    """Run 22 tests on Phase 1 implementation."""
    results = []
    store = ObservationStore()
    engine = IngestionEngine(store)

    # Test 1: Simple text ingestion
    obs_list = engine.ingest("The server is down", source="user")
    results.append(("Simple text ingestion", len(obs_list) == 1 and "user" in obs_list[0].tags))

    # Test 2: Text normalization (punctuation)
    obs_list = engine.ingest("No punctuation", source="user")
    results.append(("Text normalization", obs_list[0].text.endswith(".")))

    # Test 3: Empty string rejection
    obs_list = engine.ingest("   ", source="user")
    results.append(("Empty string rejection", len(obs_list) == 0))

    # Test 4: Dict ingestion
    obs_list = engine.ingest({"error": "timeout", "code": 500}, source="system")
    results.append(("Dict ingestion", len(obs_list) == 2))

    # Test 5: Batch ingestion (list of strings)
    obs_list = engine.ingest(["Event 1", "Event 2", "Event 3"], source="user")
    results.append(("Batch ingestion", len(obs_list) == 3))

    # Test 6: Mixed batch (tuples with source)
    obs_list = engine.ingest([
        ("user", "User action"),
        ("system", "System event"),
    ])
    results.append(("Mixed batch", len(obs_list) == 2))

    # Test 7: Source tagging
    obs_list = engine.ingest("Test", source="user")
    results.append(("Source tagging", "user" in obs_list[0].tags))

    # Test 8: Auto-tagging (definition)
    obs_list = engine.ingest("The system is a process engine", source="system")
    results.append(("Auto-tag: definition", "definition" in obs_list[0].tags and obs_list[0].level == 0))

    # Test 9: Auto-tagging (mechanism)
    obs_list = engine.ingest("The engine processes data continuously", source="system")
    results.append(("Auto-tag: mechanism", "mechanism" in obs_list[0].tags and obs_list[0].level == 1))

    # Test 10: Auto-tagging (cause)
    obs_list = engine.ingest("This causes an error in the system", source="system")
    results.append(("Auto-tag: cause", "cause" in obs_list[0].tags and obs_list[0].level == 2))

    # Test 11: Auto-tagging (effect)
    obs_list = engine.ingest("The result is a complete failure", source="system")
    results.append(("Auto-tag: effect", "effect" in obs_list[0].tags and obs_list[0].level == 3))

    # Test 12: Auto-tagging (outcome)
    obs_list = engine.ingest("Finally, the system halts permanently", source="system")
    results.append(("Auto-tag: outcome", "outcome" in obs_list[0].tags and obs_list[0].level == 4))

    # Test 13: Sensor ingestion
    obs_list = engine.ingest_sensor("temperature", 42.5, "celsius")
    results.append(("Sensor ingestion", len(obs_list) == 1 and "sensor" in obs_list[0].tags and "42.5" in obs_list[0].text))

    # Test 14: Timer ingestion
    obs_list = engine.ingest_timer("heartbeat", 1500.0)
    results.append(("Timer ingestion", len(obs_list) == 1 and "timer" in obs_list[0].tags and "1500" in obs_list[0].text))

    # Test 15: Network ingestion
    obs_list = engine.ingest_network(404, "/api/users", "Not found")
    results.append(("Network ingestion", len(obs_list) == 1 and "network" in obs_list[0].tags and "404" in obs_list[0].text))

    # Test 16: ID auto-increment
    id_list = [o.id for o in store.all()]
    results.append(("ID auto-increment (no duplicates)", len(id_list) == len(set(id_list)) and id_list == sorted(id_list)))

    # Test 17: Ingestion log recorded
    log = engine.get_log()
    results.append(("Ingestion log recorded", len(log) >= 15))

    # Test 18: Long text truncation
    long_text = "A" * 600
    obs_list = engine.ingest(long_text, source="user")
    results.append(("Long text truncated to 500 chars", len(obs_list[0].text) <= 502))

    # Test 19: Store integration
    results.append(("Store integration (all observations present)", len(store) >= 15))

    # Test 20: File ingestion (create temp file)
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write("Line 1\n")
        f.write("Line 2\n")
        f.write("Line 3\n")
        temp_path = f.name
    obs_list = engine.ingest_file(temp_path)
    results.append(("File ingestion", len(obs_list) >= 3))
    import os
    os.unlink(temp_path)

    # Test 21: Clear log
    engine.clear_log()
    results.append(("Clear log", len(engine.get_log()) == 0))

    # Test 22: Observation immutability after ingestion
    obs_list = engine.ingest("Test", source="user")
    try:
        obs_list[0].text = "Modified"
        results.append(("Observation immutable after ingestion", False))
    except AttributeError:
        results.append(("Observation immutable after ingestion", True))

    # Print results
    passed = sum(1 for r in results if r[1] == True)
    failed = sum(1 for r in results if r[1] != True)
    for desc, ok, *rest in results:
        status = "PASS" if ok else "FAIL"
        detail = f" — {rest[0]}" if rest else ""
        print(f"  [{status}] {desc}{detail}")
    print(f"\n{passed} passed, {failed} failed")
    return failed == 0


# ============================================================================
# MAIN — Demonstrate Step 1
# ============================================================================

if __name__ == "__main__":
    print("STEP 1 — The Ingestion Engine (The Senses)")
    print("The engine's first contact with the raw world.\n")

    store = ObservationStore()
    engine = IngestionEngine(store)

    # Demonstrate various ingestion types
    print("=== INGESTION DEMONSTRATIONS ===\n")

    # 1. Raw text
    print("1. Raw text:")
    obs = engine.ingest("The server is down", source="user")
    print(f"   → {obs[0]}\n")

    # 2. Structured dict
    print("2. Structured dict (API error):")
    obs = engine.ingest({
        "message": "Database connection failed",
        "code": 500,
        "retry_after": 30
    }, source="system")
    for o in obs:
        print(f"   → {o}")
    print()

    # 3. Sensor reading
    print("3. Sensor reading:")
    obs = engine.ingest_sensor("temperature", 42.5, "celsius")
    print(f"   → {obs[0]}\n")

    # 4. Network response
    print("4. Network response:")
    obs = engine.ingest_network(503, "/api/status", "Service unavailable")
    print(f"   → {obs[0]}\n")

    # 5. Timer event
    print("5. Timer event:")
    obs = engine.ingest_timer("heartbeat", 2500.0)
    print(f"   → {obs[0]}\n")

    # 6. Batch ingestion
    print("6. Batch ingestion (list of events):")
    obs = engine.ingest([
        "User logged in",
        "User accessed dashboard",
        "User clicked export button",
    ], source="user")
    for o in obs:
        print(f"   → {o}")
    print()

    # 7. Mixed source batch
    print("7. Mixed source batch (tuples):")
    obs = engine.ingest([
        ("sensor", "Motion detected in corridor 3"),
        ("network", "Latency spike: 500ms"),
        ("system", "Memory usage at 85%"),
    ])
    for o in obs:
        print(f"   → {o}")
    print()

    # Show store state
    print(f"=== STORE STATE ===")
    print(f"  Total observations: {len(store)}")
    print(f"  Next ID: {store.get_next_id()}")
    print(f"  By tag 'user': {len(store.by_tag('user'))}")
    print(f"  By tag 'system': {len(store.by_tag('system'))}")
    print(f"  By tag 'sensor': {len(store.by_tag('sensor'))}")
    print(f"  By level 0 (definition): {len(store.by_level(0))}")
    print(f"  By level 2 (cause): {len(store.by_level(2))}")
    print()

    # Show ingestion log
    print(f"=== INGESTION LOG (last 3 entries) ===")
    for entry in engine.get_log()[-3:]:
        print(f"  [{entry['source']}] {entry['raw'][:50]}... → id={entry['observation_id']}, tags={entry['tags']}")
    print()

    # Run self-test
    print()
    all_pass = self_test()
    exit(0 if all_pass else 1)
