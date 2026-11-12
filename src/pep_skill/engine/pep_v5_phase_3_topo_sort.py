"""
STEP 3 — Topological Sort (The Heartbeat)
Orders the graph so causes always come before effects.

This is where narrative learns to flow forward in time.
"""

from typing import List, Dict, Set, Tuple
from collections import defaultdict, deque

# Import Phase 2
from .pep_v5_phase_2_graph_build import KnowledgeGraph, Edge


# ============================================================================
# TOPOLOGICAL SORT — Kahn's Algorithm
# ============================================================================

def phase_topo_sort(graph: KnowledgeGraph) -> Tuple[List[int], List[List[int]]]:
    """
    Perform topological sort on the knowledge graph using Kahn's algorithm.
    
    Returns:
        (causal_flow, waves)
        - causal_flow: Linear ordering of node IDs (causes before effects)
        - waves: Groups of nodes that can be processed in parallel
    """
    # Build in-degree map
    in_degree = defaultdict(int)
    all_nodes = set()

    for edge in graph.edges:
        all_nodes.add(edge.source_id)
        all_nodes.add(edge.target_id)
        in_degree[edge.target_id] += 1

    # Initialize queue with nodes that have no incoming edges
    queue = deque([node_id for node_id in all_nodes if in_degree[node_id] == 0])

    causal_flow = []
    waves = []

    # Process nodes in waves (level by level)
    while queue:
        wave = list(queue)
        waves.append(wave)
        causal_flow.extend(wave)

        next_queue = deque()

        # For each node in current wave
        for node_id in wave:
            # Find all outgoing edges
            for edge in graph.get_outgoing_edges(node_id):
                in_degree[edge.target_id] -= 1
                if in_degree[edge.target_id] == 0:
                    next_queue.append(edge.target_id)

        queue = next_queue

    # Check for cycles (any remaining nodes with in_degree > 0)
    remaining = [n for n in all_nodes if in_degree[n] > 0]
    if remaining:
        # Append remaining nodes (cycle detected)
        causal_flow.extend(remaining)
        waves.append(remaining)

    return causal_flow, waves


# ============================================================================
# VALIDATION
# ============================================================================

def validate_topo_sort(graph: KnowledgeGraph, causal_flow: List[int]) -> bool:
    """
    Verify that for every edge, source appears before target in causal_flow.
    
    Returns:
        True if valid, False otherwise
    """
    position = {node_id: i for i, node_id in enumerate(causal_flow)}

    for edge in graph.edges:
        if position.get(edge.source_id, -1) >= position.get(edge.target_id, float('inf')):
            return False

    return True


def detect_cycles(graph: KnowledgeGraph) -> List[List[int]]:
    """
    Detect cycles in the graph using DFS.
    
    Returns:
        List of cycles (each cycle is a list of node IDs)
    """
    visited = set()
    rec_stack = set()
    cycles = []

    def dfs(node_id, path):
        visited.add(node_id)
        rec_stack.add(node_id)
        path.append(node_id)

        for edge in graph.get_outgoing_edges(node_id):
            target = edge.target_id
            if target not in visited:
                dfs(target, path[:])
            elif target in rec_stack:
                # Cycle detected
                cycle_start = path.index(target)
                cycle = path[cycle_start:] + [target]
                cycles.append(cycle)

        rec_stack.remove(node_id)

    # Get all nodes
    all_nodes = set()
    for edge in graph.edges:
        all_nodes.add(edge.source_id)
        all_nodes.add(edge.target_id)

    for node_id in all_nodes:
        if node_id not in visited:
            dfs(node_id, [])

    return cycles


# ============================================================================
# SELF-TEST
# ============================================================================

def self_test() -> bool:
    """Run tests on Phase 3 implementation."""
    results = []

    # Create a simple test graph
    from .pep_v5_phase_2_graph_build import EdgeType

    graph = KnowledgeGraph()

    # Add edges: 1 -> 2 -> 3 -> 4 -> 5 (linear chain)
    graph.add_edge(Edge(1, 2, EdgeType.DEFINES))
    graph.add_edge(Edge(2, 3, EdgeType.ENABLES))
    graph.add_edge(Edge(3, 4, EdgeType.CAUSES))
    graph.add_edge(Edge(4, 5, EdgeType.RESULTS_IN))

    # Test 1: Topo sort produces valid ordering
    causal_flow, waves = phase_topo_sort(graph)
    results.append(("Topo sort produces ordering", len(causal_flow) > 0))

    # Test 2: Validation passes
    valid = validate_topo_sort(graph, causal_flow)
    results.append(("Topo sort validation passes", valid))

    # Test 3: Waves are non-empty
    results.append(("Waves created", len(waves) > 0))

    # Test 4: All nodes in causal_flow
    results.append(("All nodes in causal_flow", len(causal_flow) == 5))

    # Test 5: No cycles in linear graph
    cycles = detect_cycles(graph)
    results.append(("No cycles detected in linear graph", len(cycles) == 0))

    # Test 6: Cycle detection works (create cycle)
    graph2 = KnowledgeGraph()
    graph2.add_edge(Edge(1, 2, EdgeType.DEFINES))
    graph2.add_edge(Edge(2, 3, EdgeType.ENABLES))
    graph2.add_edge(Edge(3, 1, EdgeType.CAUSES))  # Creates cycle
    cycles2 = detect_cycles(graph2)
    results.append(("Cycle detection works", len(cycles2) > 0))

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
    print("STEP 3 — Topological Sort (The Heartbeat)")
    print("Ordering causality so causes come before effects.\n")

    from .pep_v5_phase_2_graph_build import EdgeType

    # Create test graph
    graph = KnowledgeGraph()
    graph.add_edge(Edge(1, 2, EdgeType.DEFINES))
    graph.add_edge(Edge(2, 3, EdgeType.ENABLES))
    graph.add_edge(Edge(3, 4, EdgeType.CAUSES))
    graph.add_edge(Edge(4, 5, EdgeType.RESULTS_IN))

    print("=== GRAPH ===")
    for edge in graph.edges:
        print(f"  {edge}")
    print()

    # Perform topo sort
    print("Performing topological sort...")
    causal_flow, waves = phase_topo_sort(graph)

    print(f"\n=== CAUSAL FLOW ===")
    print(f"  {causal_flow}")

    print(f"\n=== WAVES (Parallel Processing Groups) ===")
    for i, wave in enumerate(waves):
        print(f"  Wave {i}: {wave}")

    # Validate
    print(f"\n=== VALIDATION ===")
    valid = validate_topo_sort(graph, causal_flow)
    print(f"  Topo sort valid: {valid}")

    # Detect cycles
    cycles = detect_cycles(graph)
    print(f"  Cycles detected: {len(cycles)}")
    if cycles:
        for cycle in cycles:
            print(f"    → {cycle}")
    print()

    # Run self-test
    print()
    all_pass = self_test()
    exit(0 if all_pass else 1)
