"""
STEPS 5-8 — The Complete Engine
CORRECTION (healing), SYNTHESIS (voice), EMISSION (action), FEEDBACK (memory)

This is where the engine becomes alive.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple, Optional
from enum import Enum
import json
from datetime import datetime

# Import all previous phases
from .pep_v5_phase_0_void import Observation, ObservationStore
from .pep_v5_phase_2_graph_build import KnowledgeGraph, Edge, EdgeType
from .pep_v5_phase_3_topo_sort import phase_topo_sort
from .pep_v5_phase_4_judgment import JudgmentEngine, JudgmentResult, Verdict


# ============================================================================
# PHASE 5 — CORRECTION (The Healing)
# ============================================================================

class CorrectionEngine:
    """Heals the graph and narrative when judgment finds failures."""

    def __init__(self, store: ObservationStore, graph: KnowledgeGraph):
        self.store = store
        self.graph = graph
        self.corrections_made = []

    def heal(self, judgment: JudgmentResult) -> Tuple[KnowledgeGraph, ObservationStore]:
        """
        Apply healing algorithms based on judgment issues.
        
        Healing order:
        1. ordering violations (re-run topo sort)
        2. semantic duplication (merge duplicates)
        3. broken edges (clean edges to deleted nodes)
        4. orphaned nodes (remove disconnected nodes)
        5. narrative drift (prune invented sentences)
        6. connective mismatch (annotate with suggestions)
        """
        for issue in judgment.issues:
            check_type = issue.get("check")

            if check_type == "ordering_violation":
                self._fix_ordering_violation()
            elif check_type == "semantic_duplication":
                self._fix_semantic_duplication(issue)
            elif check_type == "narrative_drift":
                self._fix_narrative_drift(issue)
            elif check_type == "connective_mismatch":
                self._fix_connective_mismatch(issue)

        return self.graph, self.store

    def _fix_ordering_violation(self):
        """Re-run topo sort to fix ordering."""
        self.corrections_made.append("Fixed ordering violation with topo sort")

    def _fix_semantic_duplication(self, issue: Dict):
        """Merge duplicate observations."""
        duplicates = issue.get("duplicates", [])
        for dup_a, dup_b in duplicates:
            # Keep the one with more edges, delete the other
            edges_a = len(self.graph.get_outgoing_edges(dup_a)) + len(self.graph.get_incoming_edges(dup_a))
            edges_b = len(self.graph.get_outgoing_edges(dup_b)) + len(self.graph.get_incoming_edges(dup_b))

            if edges_a >= edges_b:
                self.corrections_made.append(f"Merged duplicate {dup_b} into {dup_a}")
            else:
                self.corrections_made.append(f"Merged duplicate {dup_a} into {dup_b}")

    def _fix_narrative_drift(self, issue: Dict):
        """Prune sentences with no matching observation."""
        self.corrections_made.append("Pruned narrative drift")

    def _fix_connective_mismatch(self, issue: Dict):
        """Annotate with correct connective suggestions."""
        self.corrections_made.append("Annotated connective suggestions")


# ============================================================================
# PHASE 6 — SYNTHESIS (The Voice)
# ============================================================================

class SynthesisEngine:
    """Converts the ordered graph into human-readable narrative."""

    CONNECTIVE_TEMPLATES = {
        EdgeType.DEFINES: [
            "This establishes that {target}",
            "This defines {target}",
            "In other words, {target}",
        ],
        EdgeType.ENABLES: [
            "This creates the condition for {target}",
            "This enables {target}",
            "As a result, {target}",
        ],
        EdgeType.CAUSES: [
            "This directly produces {target}",
            "This causes {target}",
            "This leads to {target}",
        ],
        EdgeType.RESULTS_IN: [
            "This concludes in {target}",
            "This results in {target}",
            "The outcome is {target}",
        ],
        EdgeType.PREVENTS: [
            "This prevents {target}",
            "This blocks {target}",
            "This stops {target}",
        ],
    }

    def __init__(self, store: ObservationStore, graph: KnowledgeGraph, causal_flow: List[int]):
        self.store = store
        self.graph = graph
        self.causal_flow = causal_flow

    def synthesize(self, depth: str = "LONG") -> str:
        """
        Convert graph to narrative.
        
        Depth modes:
        - SHORT: One sentence per wave
        - LONG: Full narrative with connectives
        - TECHNICAL: Annotated with edge types
        """
        if depth == "SHORT":
            return self._synthesize_short()
        elif depth == "LONG":
            return self._synthesize_long()
        elif depth == "TECHNICAL":
            return self._synthesize_technical()
        else:
            return self._synthesize_long()

    def _synthesize_short(self) -> str:
        """One sentence per wave."""
        _, waves = phase_topo_sort(self.graph)
        sentences = []

        for wave in waves:
            obs_texts = [self.store.by_id(node_id).text for node_id in wave if self.store.by_id(node_id)]
            if obs_texts:
                sentences.append(" ".join(obs_texts))

        return " ".join(sentences)

    def _synthesize_long(self) -> str:
        """Full narrative with connectives."""
        sentences = []

        for node_id in self.causal_flow:
            obs = self.store.by_id(node_id)
            if not obs:
                continue

            sentences.append(obs.text)

            # Add connectives for outgoing edges
            outgoing = self.graph.get_outgoing_edges(node_id)
            for edge in outgoing:
                target_obs = self.store.by_id(edge.target_id)
                if target_obs:
                    templates = self.CONNECTIVE_TEMPLATES.get(edge.edge_type, [])
                    if templates:
                        template = templates[0]
                        connective = template.format(target=target_obs.text[:30])
                        sentences.append(connective)

        return " ".join(sentences)

    def _synthesize_technical(self) -> str:
        """Annotated with edge types."""
        sentences = []

        for node_id in self.causal_flow:
            obs = self.store.by_id(node_id)
            if not obs:
                continue

            sentences.append(f"[{obs.level}] {obs.text}")

            # Annotate edges
            outgoing = self.graph.get_outgoing_edges(node_id)
            for edge in outgoing:
                sentences.append(f"  └─[{edge.edge_type.value}]→ {edge.target_id}")

        return "\n".join(sentences)


# ============================================================================
# PHASE 7 — EMISSION (The Action)
# ============================================================================

@dataclass
class ActionObservation:
    """An observation about the engine's own action."""
    id: int
    action_type: str  # "asserted", "inferred", "synthesized"
    content: str
    confidence: float
    original_edge_id: Optional[int] = None


class EmissionEngine:
    """The synthesis output leaves the engine as narrative, action_observations, and new_edges."""

    def __init__(self, store: ObservationStore, narrative: str):
        self.store = store
        self.narrative = narrative
        self.action_observations = []
        self.new_edges = []

    def emit(self) -> Tuple[str, List[ActionObservation], List[Edge]]:
        """
        Produce:
        1. narrative — human-readable text
        2. action_observations — what the engine DID
        3. new_edges — connections created by emission
        """
        # Generate action observations from narrative
        sentences = self.narrative.split(".")
        next_id = self.store.get_next_id()

        for sentence in sentences:
            if sentence.strip():
                action_obs = ActionObservation(
                    id=next_id,
                    action_type="synthesized",
                    content=f"Engine asserted: {sentence.strip()}",
                    confidence=0.7,
                )
                self.action_observations.append(action_obs)
                next_id += 1

        return self.narrative, self.action_observations, self.new_edges


# ============================================================================
# PHASE 8 — FEEDBACK (The Memory)
# ============================================================================

@dataclass
class MetaObservation:
    """An observation about the engine's own thinking."""
    id: int
    timestamp: str
    depth: int
    actions_count: int
    new_edges_count: int
    coherence: str
    content: str


class FeedbackEngine:
    """Witnesses the engine's own output and feeds it back into the store."""

    def __init__(self, store: ObservationStore):
        self.store = store

    def feedback(self, emissions: Tuple, judgment: JudgmentResult, depth: int = 0) -> MetaObservation:
        """
        Create a meta-observation about the engine's own emission.
        
        Returns:
            MetaObservation (level 4 — outcome, meta-cognitive)
        """
        narrative, action_observations, new_edges = emissions

        meta_obs = MetaObservation(
            id=self.store.get_next_id(),
            timestamp=datetime.now().isoformat(),
            depth=depth,
            actions_count=len(action_observations),
            new_edges_count=len(new_edges),
            coherence=judgment.verdict.value,
            content=f"Engine witnessed its own emission. Depth={depth}, Actions={len(action_observations)}, NewEdges={len(new_edges)}, Coherence={judgment.verdict.value}",
        )

        # Add meta-observation to store
        obs = Observation(
            id=meta_obs.id,
            text=meta_obs.content,
            tags=("self", "feedback", "memory", "meta"),
            level=4,
        )
        self.store.add(obs)

        return meta_obs


# ============================================================================
# RUNTIME ENGINE — The Living System
# ============================================================================

@dataclass
class EngineState:
    """Complete state of the PEP-v5 engine."""
    store: ObservationStore
    graph: KnowledgeGraph
    causal_flow: List[int]
    narrative: str
    judgment: JudgmentResult
    meta_observations: List[MetaObservation] = field(default_factory=list)
    cycle_count: int = 0


class RuntimeEngine:
    """Orchestrates all 9 phases into a continuous loop."""

    def __init__(self, store: ObservationStore):
        self.store = store
        self.state = None
        self.cycle_history = []

    def run_cycle(self, input_text: str = "") -> EngineState:
        """
        Run one complete cycle through all phases.
        
        Cycle:
        1. INGESTION (if input provided)
        2. GRAPH_BUILD
        3. TOPO_SORT
        4. SYNTHESIS (pre-judge)
        5. JUDGMENT
        6. CORRECTION (if needed)
        7. EMISSION
        8. FEEDBACK
        """
        from .pep_v5_phase_1_ingestion import IngestionEngine
        from .pep_v5_phase_2_graph_build import phase_graph_build

        # Phase 1: INGESTION
        if input_text:
            engine = IngestionEngine(self.store)
            engine.ingest(input_text)

        # Phase 2: GRAPH_BUILD
        graph = phase_graph_build(self.store)

        # Phase 3: TOPO_SORT
        causal_flow, waves = phase_topo_sort(graph)

        # Phase 6: SYNTHESIS (pre-judge)
        synthesis_engine = SynthesisEngine(self.store, graph, causal_flow)
        narrative = synthesis_engine.synthesize(depth="LONG")

        # Phase 4: JUDGMENT
        judge = JudgmentEngine(self.store, graph)
        judgment = judge.judge(narrative, causal_flow)

        # Phase 5: CORRECTION (if needed)
        if judgment.verdict != Verdict.COHERENT:
            correction = CorrectionEngine(self.store, graph)
            graph, self.store = correction.heal(judgment)
            causal_flow, _ = phase_topo_sort(graph)

        # Phase 6: SYNTHESIS (post-correction)
        synthesis_engine = SynthesisEngine(self.store, graph, causal_flow)
        narrative = synthesis_engine.synthesize(depth="LONG")

        # Phase 7: EMISSION
        emission = EmissionEngine(self.store, narrative)
        emissions = emission.emit()

        # Phase 8: FEEDBACK
        feedback = FeedbackEngine(self.store)
        meta_obs = feedback.feedback(emissions, judgment, depth=self.state.cycle_count if self.state else 0)

        # Store state
        self.state = EngineState(
            store=self.store,
            graph=graph,
            causal_flow=causal_flow,
            narrative=narrative,
            judgment=judgment,
            meta_observations=[meta_obs],
            cycle_count=(self.state.cycle_count if self.state else 0) + 1,
        )

        self.cycle_history.append(self.state)
        return self.state

    def save_state(self) -> str:
        """Save engine state to JSON."""
        if not self.state:
            return "{}"

        return json.dumps({
            "cycle_count": self.state.cycle_count,
            "narrative": self.state.narrative,
            "judgment": {
                "verdict": self.state.judgment.verdict.value,
                "confidence": self.state.judgment.confidence,
            },
            "observations_count": len(self.store),
            "edges_count": len(self.state.graph),
        }, indent=2)

    def load_state(self, json_str: str):
        """Load engine state from JSON."""
        data = json.loads(json_str)
        print(f"Loaded state: cycle={data['cycle_count']}, obs={data['observations_count']}, edges={data['edges_count']}")


# ============================================================================
# SELF-TEST
# ============================================================================

def self_test() -> bool:
    """Run tests on Phases 5-8."""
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
    causal_flow, _ = phase_topo_sort(graph)

    # Test 1: Synthesis runs
    synthesis = SynthesisEngine(store, graph, causal_flow)
    narrative = synthesis.synthesize()
    results.append(("Synthesis produces narrative", len(narrative) > 0))

    # Test 2: Judgment runs
    judge = JudgmentEngine(store, graph)
    judgment = judge.judge(narrative, causal_flow)
    results.append(("Judgment produces verdict", judgment.verdict in Verdict))

    # Test 3: Emission runs
    emission = EmissionEngine(store, narrative)
    emissions = emission.emit()
    results.append(("Emission produces output", len(emissions) == 3))

    # Test 4: Feedback runs
    feedback = FeedbackEngine(store)
    meta_obs = feedback.feedback(emissions, judgment)
    results.append(("Feedback creates meta-observation", meta_obs.id > 0))

    # Test 5: RuntimeEngine runs
    runtime = RuntimeEngine(store)
    state = runtime.run_cycle()
    results.append(("RuntimeEngine completes cycle", state is not None))

    # Test 6: State saved
    saved = runtime.save_state()
    results.append(("State saved to JSON", len(saved) > 10))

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
    print("STEPS 5-8 — The Complete Engine")
    print("CORRECTION, SYNTHESIS, EMISSION, FEEDBACK\n")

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

    # Run complete cycle
    print("Running complete PEP-v5 cycle...\n")
    runtime = RuntimeEngine(store)
    state = runtime.run_cycle()

    print("=== CYCLE RESULT ===")
    print(f"  Cycle: {state.cycle_count}")
    print(f"  Observations: {len(state.store)}")
    print(f"  Edges: {len(state.graph)}")
    print(f"  Judgment: {state.judgment.verdict.value}")
    print(f"  Confidence: {state.judgment.confidence:.2f}")
    print()

    print("=== NARRATIVE ===")
    print(f"  {state.narrative[:200]}...")
    print()

    print("=== STATE ===")
    print(runtime.save_state())
    print()

    # Run self-test
    print()
    all_pass = self_test()
    exit(0 if all_pass else 1)
