"""
STEP 0 — The Observation Cell (VOID Phase)
The genetic code of the engine. All phases declared as stubs.

This is the foundation. Every piece of information in PEP-v5 is an Observation.
"""

from dataclasses import dataclass
from typing import Tuple, List, Dict, Optional
import json
import re

# ============================================================================
# CORE DATA STRUCTURE — The Observation Cell
# ============================================================================

@dataclass(frozen=True)
class Observation:
    """
    An immutable atom of thought.
    
    Attributes:
        id: Unique identifier (int)
        text: Content (max 500 chars)
        tags: Classification labels (tuple of strings)
        level: Causal depth (0-4)
            0 = definition (what something IS)
            1 = mechanism (how it WORKS)
            2 = cause (what TRIGGERS it)
            3 = effect (what it PRODUCES)
            4 = outcome (the FINAL result)
    """
    id: int
    text: str
    tags: Tuple[str, ...]
    level: int

    def __post_init__(self):
        # Validate level
        if not (0 <= self.level <= 4):
            raise ValueError(f"Level must be 0-4, got {self.level}")
        # Validate text length
        if len(self.text) > 500:
            raise ValueError(f"Text exceeds 500 chars: {len(self.text)}")
        # Validate text is not empty
        if not self.text.strip():
            raise ValueError("Text cannot be empty")

    def __str__(self):
        level_names = ["definition", "mechanism", "cause", "effect", "outcome"]
        return f"[{self.id}] ({level_names[self.level]}) {self.text[:60]}... | tags={self.tags}"


# ============================================================================
# STORE — The Memory Substrate
# ============================================================================

class ObservationStore:
    """
    A persistent store of Observations.
    Supports querying by ID, tag, and level.
    """

    def __init__(self):
        self._observations: Dict[int, Observation] = {}
        self._next_id = 1

    def add(self, obs: Observation):
        """Add an observation to the store."""
        if obs.id in self._observations:
            raise ValueError(f"Observation with id {obs.id} already exists")
        self._observations[obs.id] = obs
        self._next_id = max(self._next_id, obs.id + 1)

    def by_id(self, obs_id: int) -> Optional[Observation]:
        """Retrieve observation by ID."""
        return self._observations.get(obs_id)

    def by_tag(self, tag: str) -> List[Observation]:
        """Retrieve all observations with a specific tag."""
        return [obs for obs in self._observations.values() if tag in obs.tags]

    def by_level(self, level: int) -> List[Observation]:
        """Retrieve all observations at a specific causal level."""
        return [obs for obs in self._observations.values() if obs.level == level]

    def all(self) -> List[Observation]:
        """Return all observations."""
        return list(self._observations.values())

    def get_next_id(self) -> int:
        """Get the next available ID."""
        return self._next_id

    def __len__(self):
        return len(self._observations)

    def __str__(self):
        return f"ObservationStore({len(self)} observations)"

    def to_json(self) -> str:
        """Serialize to JSON."""
        data = {
            "observations": [
                {
                    "id": obs.id,
                    "text": obs.text,
                    "tags": list(obs.tags),
                    "level": obs.level,
                }
                for obs in self._observations.values()
            ],
            "next_id": self._next_id,
        }
        return json.dumps(data, indent=2)

    @classmethod
    def from_json(cls, json_str: str) -> "ObservationStore":
        """Deserialize from JSON."""
        store = cls()
        data = json.loads(json_str)
        for obs_data in data["observations"]:
            obs = Observation(
                id=obs_data["id"],
                text=obs_data["text"],
                tags=tuple(obs_data["tags"]),
                level=obs_data["level"],
            )
            store.add(obs)
        store._next_id = data["next_id"]
        return store


# ============================================================================
# AUTO-TAGGING — Phase 2 Instinct (Stub)
# ============================================================================

def phase_tag(text: str, next_id: int = 1) -> Observation:
    """
    Auto-tag text based on linguistic patterns.
    Returns an Observation with inferred tags and level.
    
    Patterns:
    - "X is Y" → definition (level 0)
    - "X does Y" / "X processes" → mechanism (level 1)
    - "X causes Y" / "X triggers" → cause (level 2)
    - "X results in Y" / "X produces" → effect (level 3)
    - "Finally X" / "X halts" → outcome (level 4)
    - Default → perception (level 0)
    """
    text_lower = text.lower()
    tags = []
    level = 0

    # Definition pattern: "X is Y" (identity)
    if re.search(r'\b(is|are|was|were)\b', text_lower) and not re.search(r'\b(causes?|triggers?|results?|produces?)\b', text_lower):
        tags.append("definition")
        level = 0

    # Mechanism pattern: "X does Y", "X processes"
    elif re.search(r'\b(does|processes?|executes?|runs?|operates?|works?|functions?)\b', text_lower):
        tags.append("mechanism")
        level = 1

    # Cause pattern: "X causes Y", "X triggers"
    elif re.search(r'\b(causes?|triggers?|leads? to|produces?)\b', text_lower):
        tags.append("cause")
        level = 2

    # Effect pattern: "X results in Y", "X produces"
    elif re.search(r'\b(results? in|produces?|yields?|generates?|creates?)\b', text_lower):
        tags.append("effect")
        level = 3

    # Outcome pattern: "Finally X", "X halts"
    elif re.search(r'\b(finally|ultimately|eventually|halts?|stops?|ends?|concludes?)\b', text_lower):
        tags.append("outcome")
        level = 4

    # Default: perception
    else:
        tags.append("perception")
        level = 0

    # Add system tag
    tags.append("system")

    return Observation(
        id=next_id,
        text=text,
        tags=tuple(tags),
        level=level,
    )


# ============================================================================
# PHASE STUBS — Declared but not implemented
# ============================================================================

def phase_ingestion(text: str, source: str = "user") -> Observation:
    """Phase 1: INGESTION — Convert raw input to Observation."""
    raise NotImplementedError("Phase 1 stub")

def phase_graph_build(store: ObservationStore) -> Dict:
    """Phase 2: GRAPH_BUILD — Connect observations into knowledge graph."""
    raise NotImplementedError("Phase 2 stub")

def phase_topo_sort(graph: Dict) -> List[int]:
    """Phase 3: TOPO_SORT — Order causality (causes before effects)."""
    raise NotImplementedError("Phase 3 stub")

def phase_judgment(graph: Dict, narrative: str) -> Dict:
    """Phase 4: JUDGMENT — Self-check for coherence."""
    raise NotImplementedError("Phase 4 stub")

def phase_correction(graph: Dict, judgment: Dict) -> Dict:
    """Phase 5: CORRECTION — Heal broken reasoning."""
    raise NotImplementedError("Phase 5 stub")

def phase_synthesis(graph: Dict, causal_flow: List[int]) -> str:
    """Phase 6: SYNTHESIS — Convert graph to narrative."""
    raise NotImplementedError("Phase 6 stub")

def phase_emission(narrative: str) -> Dict:
    """Phase 7: EMISSION — Output becomes action observations."""
    raise NotImplementedError("Phase 7 stub")

def phase_feedback(emissions: Dict, store: ObservationStore) -> ObservationStore:
    """Phase 8: FEEDBACK — Witness own output and remember."""
    raise NotImplementedError("Phase 8 stub")


# ============================================================================
# SELF-TEST
# ============================================================================

def self_test() -> bool:
    """Run 15 tests on Phase 0 implementation."""
    results = []

    # Test 1: Create observation
    obs = Observation(id=1, text="Test observation", tags=("test",), level=0)
    results.append(("Create observation", obs.id == 1))

    # Test 2: Observation immutability
    try:
        obs.text = "Modified"
        results.append(("Observation immutable", False))
    except AttributeError:
        results.append(("Observation immutable", True))

    # Test 3: Store add
    store = ObservationStore()
    store.add(obs)
    results.append(("Store add", len(store) == 1))

    # Test 4: Store by_id
    retrieved = store.by_id(1)
    results.append(("Store by_id", retrieved.text == "Test observation"))

    # Test 5: Store by_tag
    results.append(("Store by_tag", len(store.by_tag("test")) == 1))

    # Test 6: Store by_level
    obs2 = Observation(id=2, text="Level 2", tags=("test",), level=2)
    store.add(obs2)
    results.append(("Store by_level", len(store.by_level(2)) == 1))

    # Test 7: Store next_id
    results.append(("Store next_id", store.get_next_id() == 3))

    # Test 8: JSON round-trip
    json_str = store.to_json()
    store2 = ObservationStore.from_json(json_str)
    results.append(("Store JSON round-trip", len(store2) == 2 and store2.by_id(1).text == obs.text))

    # Test 9: Duplicate ID rejection
    try:
        store.add(Observation(id=1, text="Duplicate", tags=("test",), level=0))
        results.append(("Reject duplicate ID", False))
    except ValueError:
        results.append(("Reject duplicate ID", True))

    # Test 10: Tagging — definition detection
    tagged = phase_tag("The system is a process engine", next_id=10)
    results.append(("Tagging: definition detected", "definition" in tagged.tags and tagged.level == 0))

    # Test 11: Tagging — mechanism detection
    tagged_mech = phase_tag("The engine processes data continuously", next_id=11)
    results.append(("Tagging: mechanism detected", "mechanism" in tagged_mech.tags and tagged_mech.level == 1))

    # Test 12: Tagging — cause detection
    tagged_cause = phase_tag("This causes an error in the system", next_id=12)
    results.append(("Tagging: cause detected", "cause" in tagged_cause.tags and tagged_cause.level == 2))

    # Test 13: Tagging — effect detection
    tagged_effect = phase_tag("The result is a complete failure", next_id=13)
    results.append(("Tagging: effect detected", "effect" in tagged_effect.tags and tagged_effect.level == 3))

    # Test 14: Tagging — outcome detection
    tagged_outcome = phase_tag("Finally, the system halts permanently", next_id=14)
    results.append(("Tagging: outcome detected", "outcome" in tagged_outcome.tags and tagged_outcome.level == 4))

    # Test 15: Tagging — default perception
    tagged_perc = phase_tag("Something happened", next_id=15)
    results.append(("Tagging: default perception", "perception" in tagged_perc.tags and tagged_perc.level == 0))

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
# MAIN — Demonstrate Step 0
# ============================================================================

if __name__ == "__main__":
    print("STEP 0 — The Observation Cell")
    print("The genetic code of the engine. All phases declared as stubs.\n")

    # Demonstrate creating observations
    print("Creating observations...")
    obs1 = Observation(
        id=1,
        text="The server returned a 500 error",
        tags=("perception", "system", "failure"),
        level=0,
    )
    obs2 = Observation(
        id=2,
        text="The database connection timed out",
        tags=("mechanism", "system"),
        level=1,
    )
    obs3 = Observation(
        id=3,
        text="The application cannot retrieve user data",
        tags=("effect", "user"),
        level=3,
    )
    print(f"  {obs1}")
    print(f"  {obs2}")
    print(f"  {obs3}")

    # Demonstrate store
    print("\nCreating observation store...")
    store = ObservationStore()
    store.add(obs1)
    store.add(obs2)
    store.add(obs3)
    print(f"  {store}")

    # Demonstrate querying
    print("\nQuerying by tag 'system':")
    for obs in store.by_tag("system"):
        print(f"  → {obs}")

    print("\nQuerying by level 3:")
    for obs in store.by_level(3):
        print(f"  → {obs}")

    # Demonstrate JSON serialization
    print("\nSerializing to JSON...")
    json_out = store.to_json()
    print(json_out[:200] + "...")

    # Demonstrate tagging
    print("\nDemonstrating auto-tagging:")
    test_texts = [
        "The system is a process engine",
        "The engine processes data continuously",
        "This causes an error in the system",
        "The result is a complete failure",
        "Finally, the system halts permanently",
        "Something happened",
    ]
    for i, text in enumerate(test_texts, 100):
        tagged = phase_tag(text, next_id=i)
        print(f"  '{text[:40]}...' → {tagged.tags}, level={tagged.level}")

    # Run self-test
    print("\n")
    all_pass = self_test()
    exit(0 if all_pass else 1)
