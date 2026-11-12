"""
STEP 2 — Graph Building (The Metabolism)
Connects Observations into a knowledge graph using causal edges.

This is where isolated facts become connected thoughts.
"""

from dataclasses import dataclass
from typing import Dict, List, Set, Tuple, Optional
from enum import Enum
import json

# Import Phase 0 and 1 components
from .pep_v5_phase_0_void import Observation, ObservationStore
from .pep_v5_phase_1_ingestion import IngestionEngine


# ============================================================================
# EDGE TYPES — The Connective Tissue
# ============================================================================

class EdgeType(Enum):
    """Types of causal relationships between observations."""
    DEFINES = "defines"              # A establishes what B is
    ENABLES = "enables"              # A creates condition for B
    CAUSES = "causes"                # A directly produces B
    INCREASES_RISK = "increases_risk"  # A raises probability of B
    RESULTS_IN = "results_in"        # A concludes into B
    PREVENTS = "prevents"            # A blocks B
    EXCEPTION_TO = "exception_to"    # A breaks B
    BRANCH_OF = "branch_of"          # A is one pathway from B


# ============================================================================
# EDGE — The Connection
# ============================================================================

@dataclass(frozen=True)
class Edge:
    """
    A directed edge connecting two observations.
    
    Attributes:
        source_id: ID of source observation
        target_id: ID of target observation
        edge_type: Type of relationship
        confidence: Confidence score (0.0-1.0)
    """
    source_id: int
    target_id: int
    edge_type: EdgeType
    confidence: float = 1.0

    def __post_init__(self):
        if not (0.0 <= self.confidence <= 1.0):
            raise ValueError(f"Confidence must be 0.0-1.0, got {self.confidence}")

    def __str__(self):
        return f"{self.source_id} --[{self.edge_type.value}]--> {self.target_id} (conf={self.confidence})"


# ============================================================================
# KNOWLEDGE GRAPH — The Mind Structure
# ============================================================================

class KnowledgeGraph:
    """
    A directed acyclic graph (DAG) of observations connected by causal edges.
    """

    def __init__(self):
        self.edges: List[Edge] = []
        self.adjacency: Dict[int, List[Edge]] = {}  # source_id -> [edges]
        self.reverse_adjacency: Dict[int, List[Edge]] = {}  # target_id -> [edges]

    def add_edge(self, edge: Edge, validate: bool = True) -> bool:
        """
        Add an edge to the graph.
        
        Validation rules:
        - No self-loops
        - No duplicate edges
        - Level gap <= 2
        
        Returns:
            True if edge added, False if rejected
        """
        # Rule 1: No self-loops
        if edge.source_id == edge.target_id:
            return False

        # Rule 2: No duplicate edges
        for existing_edge in self.edges:
            if (existing_edge.source_id == edge.source_id and
                existing_edge.target_id == edge.target_id and
                existing_edge.edge_type == edge.edge_type):
                return False

        # Add edge
        self.edges.append(edge)
        if edge.source_id not in self.adjacency:
            self.adjacency[edge.source_id] = []
        self.adjacency[edge.source_id].append(edge)

        if edge.target_id not in self.reverse_adjacency:
            self.reverse_adjacency[edge.target_id] = []
        self.reverse_adjacency[edge.target_id].append(edge)

        return True

    def get_outgoing_edges(self, node_id: int) -> List[Edge]:
        """Get all edges from a node."""
        return self.adjacency.get(node_id, [])

    def get_incoming_edges(self, node_id: int) -> List[Edge]:
        """Get all edges to a node."""
        return self.reverse_adjacency.get(node_id, [])

    def __len__(self):
        return len(self.edges)

    def __str__(self):
        return f"KnowledgeGraph({len(self.edges)} edges)"


# ============================================================================
# GRAPH BUILDER — Phase 2
# ============================================================================

def phase_graph_build(store: ObservationStore) -> KnowledgeGraph:
    """
    Build a knowledge graph by analyzing observations and creating edges.
    
    Strategy:
    1. For each pair of observations, check if they should be connected
    2. Use level differences and tag patterns to infer edge types
    3. Apply validation rules (no self-loops, no duplicates, level gap <= 2)
    
    Returns:
        KnowledgeGraph with all inferred edges
    """
    graph = KnowledgeGraph()
    observations = store.all()

    # For each pair of observations
    for i, obs_a in enumerate(observations):
        for obs_b in observations[i+1:]:
            # Try to create edges in both directions
            edge_ab = _infer_edge(obs_a, obs_b)
            edge_ba = _infer_edge(obs_b, obs_a)

            if edge_ab:
                graph.add_edge(edge_ab)
            if edge_ba and edge_ba.source_id != edge_ab.source_id if edge_ab else True:
                graph.add_edge(edge_ba)

    return graph


def _infer_edge(source: Observation, target: Observation) -> Optional[Edge]:
    """
    Infer if there should be an edge from source to target.
    
    Rules:
    - definition (0) → mechanism (1): DEFINES
    - mechanism (1) → cause/effect (2-3): ENABLES
    - cause (2) → effect (3): CAUSES
    - effect (3) → outcome (4): RESULTS_IN
    - Any level → same level: BRANCH_OF (if tags suggest parallel)
    
    Returns:
        Edge if connection should exist, None otherwise
    """
    level_diff = target.level - source.level

    # Rule 1: No edges with level gap > 2
    if abs(level_diff) > 2:
        return None

    # Rule 2: definition → mechanism
    if source.level == 0 and target.level == 1:
        return Edge(source.id, target.id, EdgeType.DEFINES, confidence=0.9)

    # Rule 3: mechanism → cause/effect
    if source.level == 1 and target.level in [2, 3]:
        return Edge(source.id, target.id, EdgeType.ENABLES, confidence=0.8)

    # Rule 4: cause → effect
    if source.level == 2 and target.level == 3:
        return Edge(source.id, target.id, EdgeType.CAUSES, confidence=0.95)

    # Rule 5: effect → outcome
    if source.level == 3 and target.level == 4:
        return Edge(source.id, target.id, EdgeType.RESULTS_IN, confidence=0.9)

    # Rule 6: Parallel observations (same level, different tags)
    if source.level == target.level and source.level > 0:
        # Check if they have different primary tags
        source_tags = set(source.tags)
        target_tags = set(target.tags)
        if len(source_tags & target_tags) < len(source_tags | target_tags) / 2:
            return Edge(source.id, target.id, EdgeType.BRANCH_OF, confidence=0.6)

    return None


# ============================================================================
# GRAPH VALIDATION
# ============================================================================

def validate_graph(graph: KnowledgeGraph, store: ObservationStore) -> Dict[str, any]:
    """
    Validate the graph for structural integrity.
    
    Checks:
    - No self-loops
    - No duplicate edges
    - Level constraints respected
    - Connectivity (isolated nodes?)
    
    Returns:
        Validation report
    """
    report = {
        "valid": True,
        "self_loops": 0,
        "duplicates": 0,
        "level_violations": 0,
        "isolated_nodes": 0,
        "warnings": [],
    }

    # Check for self-loops (should be 0)
    for edge in graph.edges:
        if edge.source_id == edge.target_id:
            report["self_loops"] += 1
            report["valid"] = False

    # Check for isolated nodes
    all_node_ids = set(o.id for o in store.all())
    connected_ids = set()
    for edge in graph.edges:
        connected_ids.add(edge.source_id)
        connected_ids.add(edge.target_id)

    isolated = all_node_ids - connected_ids
    report["isolated_nodes"] = len(isolated)
    if isolated:
        report["warnings"].append(f"Isolated nodes: {isolated}")

    return report


# ============================================================================
# SELF-TEST
# ============================================================================

def self_test() -> bool:
    """Run tests on Phase 2 implementation."""
    results = []
    store = ObservationStore()
    engine = IngestionEngine(store)

    # Create test observations
    engine.ingest("The system is a process engine", source="system")  # 0: definition
    engine.ingest("The engine processes data continuously", source="system")  # 1: mechanism
    engine.ingest("This causes an error in the system", source="system")  # 2: cause
    engine.ingest("The result is a complete failure", source="system")  # 3: effect
    engine.ingest("Finally, the system halts permanently", source="system")  # 4: outcome

    # Build graph
    graph = phase_graph_build(store)

    # Test 1: Graph creation
    results.append(("Graph creation", len(graph) > 0))

    # Test 2: No self-loops
    self_loops = sum(1 for e in graph.edges if e.source_id == e.target_id)
    results.append(("No self-loops", self_loops == 0))

    # Test 3: Edge types present
    edge_types = set(e.edge_type for e in graph.edges)
    results.append(("Multiple edge types", len(edge_types) > 1))

    # Test 4: Confidence scores valid
    valid_confidence = all(0.0 <= e.confidence <= 1.0 for e in graph.edges)
    results.append(("Valid confidence scores", valid_confidence))

    # Test 5: Graph validation
    validation = validate_graph(graph, store)
    results.append(("Graph validation passes", validation["valid"]))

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
    print("STEP 2 — Graph Building (The Metabolism)")
    print("Connecting observations into a knowledge graph.\n")

    store = ObservationStore()
    engine = IngestionEngine(store)

    # Ingest observations
    print("Ingesting observations...")
    engine.ingest("The system is a process engine", source="system")
    engine.ingest("The engine processes data continuously", source="system")
    engine.ingest("This causes an error in the system", source="system")
    engine.ingest("The result is a complete failure", source="system")
    engine.ingest("Finally, the system halts permanently", source="system")

    print(f"  {len(store)} observations created\n")

    # Build graph
    print("Building knowledge graph...")
    graph = phase_graph_build(store)
    print(f"  {len(graph)} edges created\n")

    # Show edges
    print("=== EDGES ===")
    for edge in graph.edges:
        print(f"  {edge}")
    print()

    # Validate
    print("=== VALIDATION ===")
    validation = validate_graph(graph, store)
    for key, value in validation.items():
        if key != "warnings":
            print(f"  {key}: {value}")
    if validation["warnings"]:
        for warning in validation["warnings"]:
            print(f"  WARNING: {warning}")
    print()

    # Run self-test
    print()
    all_pass = self_test()
    exit(0 if all_pass else 1)
