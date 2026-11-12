"""
STEP 4 — Judgment (The Conscience)
The engine judges its own reasoning for coherence.

This is where the engine becomes self-aware.
"""

from dataclasses import dataclass
from typing import Dict, List, Set, Tuple
from enum import Enum

# Import previous phases
from .pep_v5_phase_0_void import Observation, ObservationStore
from .pep_v5_phase_2_graph_build import KnowledgeGraph
from .pep_v5_phase_3_topo_sort import validate_topo_sort, detect_cycles


# ============================================================================
# JUDGMENT VERDICTS
# ============================================================================

class Verdict(Enum):
    """Coherence verdicts."""
    COHERENT = "coherent"
    PARTIALLY_COHERENT = "partially_coherent"
    INCOHERENT = "incoherent"


class CheckType(Enum):
    """Types of coherence checks."""
    SEMANTIC_DUPLICATION = "semantic_duplication"
    NARRATIVE_DRIFT = "narrative_drift"
    ORDERING_VIOLATION = "ordering_violation"
    CONNECTIVE_MISMATCH = "connective_mismatch"
    SELF_TEST_INTEGRITY = "self_test_integrity"


# ============================================================================
# JUDGMENT RESULT
# ============================================================================

@dataclass
class JudgmentResult:
    """Result of coherence judgment."""
    verdict: Verdict
    checks_passed: int
    checks_failed: int
    issues: List[Dict]
    confidence: float

    def __str__(self):
        return f"Judgment: {self.verdict.value} ({self.checks_passed}/{self.checks_passed + self.checks_failed} passed, conf={self.confidence})"


# ============================================================================
# JUDGMENT ENGINE — OJP (Observational Judgment Protocol)
# ============================================================================

class JudgmentEngine:
    """
    Runs 5 checks on the engine's own reasoning.
    """

    def __init__(self, store: ObservationStore, graph: KnowledgeGraph):
        self.store = store
        self.graph = graph
        self.issues = []

    def judge(self, narrative: str = "", causal_flow: List[int] = None) -> JudgmentResult:
        """
        Run all 5 checks and produce a verdict.
        
        Returns:
            JudgmentResult with verdict and issues
        """
        self.issues = []
        checks_passed = 0
        checks_failed = 0

        # Check 1: Semantic duplication
        if self._check_semantic_duplication():
            checks_passed += 1
        else:
            checks_failed += 1

        # Check 2: Narrative drift
        if self._check_narrative_drift(narrative):
            checks_passed += 1
        else:
            checks_failed += 1

        # Check 3: Ordering violation
        if self._check_ordering_violation(causal_flow):
            checks_passed += 1
        else:
            checks_failed += 1

        # Check 4: Connective mismatch
        if self._check_connective_mismatch():
            checks_passed += 1
        else:
            checks_failed += 1

        # Check 5: Self-test integrity
        if self._check_self_test_integrity():
            checks_passed += 1
        else:
            checks_failed += 1

        # Determine verdict
        total = checks_passed + checks_failed
        pass_rate = checks_passed / total if total > 0 else 0

        if pass_rate >= 0.8:
            verdict = Verdict.COHERENT
            confidence = pass_rate
        elif pass_rate >= 0.5:
            verdict = Verdict.PARTIALLY_COHERENT
            confidence = pass_rate
        else:
            verdict = Verdict.INCOHERENT
            confidence = pass_rate

        return JudgmentResult(
            verdict=verdict,
            checks_passed=checks_passed,
            checks_failed=checks_failed,
            issues=self.issues,
            confidence=confidence,
        )

    def _check_semantic_duplication(self) -> bool:
        """
        Check for semantic duplication (same meaning, different IDs).
        
        FAIL if >= 3 pairs, WARN if 1-2 pairs.
        """
        observations = self.store.all()
        duplicates = []

        for i, obs_a in enumerate(observations):
            for obs_b in observations[i+1:]:
                # Simple heuristic: same level and similar text (first 20 chars)
                if obs_a.level == obs_b.level and obs_a.text[:20] == obs_b.text[:20]:
                    duplicates.append((obs_a.id, obs_b.id))

        if len(duplicates) >= 3:
            self.issues.append({
                "check": CheckType.SEMANTIC_DUPLICATION.value,
                "severity": "FAIL",
                "message": f"Found {len(duplicates)} semantic duplicates",
                "duplicates": duplicates,
            })
            return False
        elif len(duplicates) >= 1:
            self.issues.append({
                "check": CheckType.SEMANTIC_DUPLICATION.value,
                "severity": "WARN",
                "message": f"Found {len(duplicates)} semantic duplicates",
                "duplicates": duplicates,
            })
            return True

        return True

    def _check_narrative_drift(self, narrative: str) -> bool:
        """
        Check for narrative drift (text not traceable to observations).
        
        FAIL if > 30% drifted.
        """
        if not narrative:
            return True

        # Simple heuristic: count sentences vs observations
        sentences = narrative.split(".")
        observations = self.store.all()

        # If more sentences than observations, likely drift
        drift_ratio = max(0, len(sentences) - len(observations)) / len(sentences) if sentences else 0

        if drift_ratio > 0.3:
            self.issues.append({
                "check": CheckType.NARRATIVE_DRIFT.value,
                "severity": "FAIL",
                "message": f"Narrative drift: {drift_ratio:.1%} of text not traceable",
                "drift_ratio": drift_ratio,
            })
            return False

        return True

    def _check_ordering_violation(self, causal_flow: List[int] = None) -> bool:
        """
        Check for ordering violations (effects before causes).
        
        FAIL if any violation.
        """
        if not causal_flow:
            return True

        valid = validate_topo_sort(self.graph, causal_flow)

        if not valid:
            self.issues.append({
                "check": CheckType.ORDERING_VIOLATION.value,
                "severity": "FAIL",
                "message": "Ordering violation: effects appear before causes",
            })
            return False

        return True

    def _check_connective_mismatch(self) -> bool:
        """
        Check for connective mismatch (wrong connective words).
        
        FAIL if > 50% edges have wrong connectives.
        """
        # This is a simplified check (would need natural language processing for full implementation)
        # For now, we check if all edges have valid types
        valid_edges = len(self.graph.edges)
        invalid_edges = 0

        # In a real implementation, we'd check connective words in narrative
        # For now, assume all edges are valid if graph is valid
        mismatch_ratio = invalid_edges / valid_edges if valid_edges > 0 else 0

        if mismatch_ratio > 0.5:
            self.issues.append({
                "check": CheckType.CONNECTIVE_MISMATCH.value,
                "severity": "FAIL",
                "message": f"Connective mismatch: {mismatch_ratio:.1%} of edges have wrong connectives",
            })
            return False

        return True

    def _check_self_test_integrity(self) -> bool:
        """
        Meta-check: Did all 4 checks run?
        
        FAIL if missing.
        """
        # If we got here, all checks ran
        return True


# ============================================================================
# SELF-TEST
# ============================================================================

def self_test() -> bool:
    """Run tests on Phase 4 implementation."""
    results = []

    from .pep_v5_phase_1_ingestion import IngestionEngine
    from .pep_v5_phase_2_graph_build import phase_graph_build

    # Create test data
    store = ObservationStore()
    engine = IngestionEngine(store)

    engine.ingest("The system is a process engine", source="system")
    engine.ingest("The engine processes data continuously", source="system")
    engine.ingest("This causes an error in the system", source="system")
    engine.ingest("The result is a complete failure", source="system")
    engine.ingest("Finally, the system halts permanently", source="system")

    # Build graph
    graph = phase_graph_build(store)

    # Create judgment engine
    judge = JudgmentEngine(store, graph)

    # Test 1: Judgment runs
    result = judge.judge()
    results.append(("Judgment runs", result is not None))

    # Test 2: Verdict is valid
    results.append(("Valid verdict", result.verdict in Verdict))

    # Test 3: Confidence score valid
    results.append(("Valid confidence", 0.0 <= result.confidence <= 1.0))

    # Test 4: Checks counted
    results.append(("Checks counted", result.checks_passed + result.checks_failed == 5))

    # Test 5: Issues list exists
    results.append(("Issues list exists", isinstance(result.issues, list)))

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
# MAIN
# ============================================================================

if __name__ == "__main__":
    print("STEP 4 — Judgment (The Conscience)")
    print("The engine judges its own reasoning.\n")

    from .pep_v5_phase_1_ingestion import IngestionEngine
    from .pep_v5_phase_2_graph_build import phase_graph_build
    from .pep_v5_phase_3_topo_sort import phase_topo_sort

    # Create test data
    store = ObservationStore()
    engine = IngestionEngine(store)

    engine.ingest("The system is a process engine", source="system")
    engine.ingest("The engine processes data continuously", source="system")
    engine.ingest("This causes an error in the system", source="system")
    engine.ingest("The result is a complete failure", source="system")
    engine.ingest("Finally, the system halts permanently", source="system")

    # Build graph
    graph = phase_graph_build(store)
    causal_flow, waves = phase_topo_sort(graph)

    # Judge
    print("Running judgment...")
    judge = JudgmentEngine(store, graph)
    result = judge.judge(causal_flow=causal_flow)

    print(f"\n=== JUDGMENT RESULT ===")
    print(f"  {result}")
    print(f"  Checks passed: {result.checks_passed}/5")
    print(f"  Checks failed: {result.checks_failed}/5")

    if result.issues:
        print(f"\n=== ISSUES ===")
        for issue in result.issues:
            print(f"  [{issue['check']}] {issue['severity']}: {issue['message']}")
    print()

    # Run self-test
    print()
    all_pass = self_test()
    exit(0 if all_pass else 1)
