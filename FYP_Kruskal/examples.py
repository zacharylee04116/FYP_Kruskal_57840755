"""
LEARNING EXAMPLES
=================
Simple, step-by-step examples showing how to use each component.
Run each example to understand the system.
"""

from src.graph import Graph
from src.kruskal import KruskalMST
from src.union_find import UnionFind
from src.network_metrics import NetworkMetrics

# ============================================================================
# EXAMPLE 1: Understanding Union-Find
# ============================================================================

def example_union_find():
    """Demonstrate Union-Find data structure."""
    print("\n" + "="*70)
    print("EXAMPLE 1: Union-Find Data Structure")
    print("="*70)
    
    # Create Union-Find for 4 vertices
    uf = UnionFind(4)
    
    print("\nInitial state: Each vertex is its own component")
    print("  Vertices: 0, 1, 2, 3")
    
    # Union operations
    print("\nUnion(0, 1) - connect vertices 0 and 1")
    uf.union(0, 1)
    print(f"  find(0) = {uf.find(0)}, find(1) = {uf.find(1)}")
    print(f"  Are they connected? {uf.is_connected(0, 1)}")
    
    print("\nUnion(1, 2) - connect vertices 1 and 2 (thus 0-1-2 are connected)")
    uf.union(1, 2)
    print(f"  find(0) = {uf.find(0)}, find(2) = {uf.find(2)}")
    print(f"  Are 0 and 2 connected? {uf.is_connected(0, 2)}")
    
    print("\nVertex 3 is still isolated")
    print(f"  find(3) = {uf.find(3)}")
    print(f"  Are 0 and 3 connected? {uf.is_connected(0, 3)}")
    
    print("\nUnion(0, 3) - connect the isolated component")
    uf.union(0, 3)
    print(f"  Now all vertices are in one component: {uf.is_connected(2, 3)}")
    
    print("\nKey insight: Union-Find detects cycles!")
    print("  If we try to connect vertices already in same component:")
    connected = uf.is_connected(1, 3)
    print(f"  is_connected(1, 3) = {connected} (not allowed in Kruskal!)")
    
    return uf


# ============================================================================
# EXAMPLE 2: Creating and Using a Simple Graph
# ============================================================================

def example_simple_graph():
    """Create a simple graph and inspect it."""
    print("\n" + "="*70)
    print("EXAMPLE 2: Creating a Graph")
    print("="*70)
    
    # Create graph with 4 vertices
    g = Graph(4)
    
    # Add edges manually
    print("\nCreating graph with 4 vertices and adding edges:")
    edges = [
        (0, 1, 1.0),
        (1, 2, 2.0),
        (2, 3, 3.0),
        (0, 3, 5.0),
        (0, 2, 4.0),
    ]
    
    for u, v, w in edges:
        g.add_edge(u, v, w)
        print(f"  Added edge ({u}, {v}) with weight {w}")
    
    print(f"\nGraph summary:")
    print(f"  Vertices: {g.get_vertex_count()}")
    print(f"  Edges: {g.get_edge_count()}")
    
    # Show sorted edges
    print(f"\nEdges sorted by weight:")
    sorted_edges = g.get_sorted_edges()
    for i, (weight, u, v) in enumerate(sorted_edges, 1):
        print(f"  {i}. ({u}, {v}): weight = {weight}")
    
    return g


# ============================================================================
# EXAMPLE 3: Running Kruskal on Simple Graph
# ============================================================================

def example_kruskal_simple():
    """Run Kruskal on a simple manual example."""
    print("\n" + "="*70)
    print("EXAMPLE 3: Running Kruskal's Algorithm")
    print("="*70)
    
    # Create graph
    g = Graph(4)
    edges = [
        (0, 1, 1.0),
        (1, 2, 2.0),
        (2, 3, 3.0),
        (0, 3, 5.0),
        (0, 2, 4.0),
    ]
    
    for u, v, w in edges:
        g.add_edge(u, v, w)
    
    print("\nGraph edges (already shown above)")
    
    # Run Kruskal
    print("\n--- Running Kruskal ---")
    mst = KruskalMST(g)
    result = mst.find_mst()
    
    print(f"\nMinimum Spanning Tree:")
    print(f"  Edges selected: {len(result['edges'])}")
    print(f"  Total weight: {result['total_weight']:.1f}")
    print(f"  Is connected graph: {result['is_connected']}")
    
    print(f"\nMST Edges:")
    for i, (weight, u, v) in enumerate(result['edges'], 1):
        print(f"  {i}. ({u}, {v}): weight = {weight}")
    
    # Show algorithm execution stats
    stats = mst.get_stats()
    print(f"\nExecution stats:")
    print(f"  Edges examined: {stats['edges_examined']}")
    print(f"  Cycles avoided: {stats['cycles_avoided']}")
    
    return g, mst


# ============================================================================
# EXAMPLE 4: Network Metrics Analysis
# ============================================================================

def example_network_metrics():
    """Analyze network metrics on a graph."""
    print("\n" + "="*70)
    print("EXAMPLE 4: Network Metrics Analysis")
    print("="*70)
    
    # Create a slightly larger graph for interesting metrics
    g = Graph(5)
    edges = [
        (0, 1, 1),
        (0, 2, 2),
        (0, 3, 3),
        (1, 2, 2),
        (1, 3, 3),
        (1, 4, 4),
        (2, 3, 2),
        (2, 4, 3),
        (3, 4, 1),
    ]
    
    for u, v, w in edges:
        g.add_edge(u, v, w)
    
    # Run Kruskal
    mst = KruskalMST(g)
    result = mst.find_mst()
    
    # Calculate metrics
    print(f"\nAnalyzing metrics for this graph...")
    metrics = NetworkMetrics(g, mst.get_mst_edges(), result['total_weight'])
    
    # Get degree distribution
    deg_stats = metrics.calculate_degree_distribution()
    print(f"\nDegree Distribution:")
    print(f"  Min degree: {deg_stats['min_degree']}")
    print(f"  Max degree: {deg_stats['max_degree']}")
    print(f"  Avg degree: {deg_stats['avg_degree']:.2f}")
    print(f"  Individual degrees: {deg_stats['degrees']}")
    
    # Get density
    density = metrics.calculate_density()
    print(f"\nGraph Density: {density:.3f}")
    print(f"  (0=sparse, 1=complete)")
    
    # Get clustering coefficient
    clustering = metrics.calculate_avg_clustering_coefficient()
    print(f"\nAverage Clustering Coefficient: {clustering:.3f}")
    print(f"  (measure of local connectedness)")
    
    # Get MST metrics
    mst_metrics = metrics.calculate_mst_metrics()
    print(f"\nMST Metrics:")
    print(f"  Total weight: {mst_metrics['total_weight']:.1f}")
    print(f"  Number of edges: {mst_metrics['num_edges']}")
    print(f"  Avg degree in MST: {mst_metrics['avg_degree']:.2f}")
    
    return g, mst, metrics


# ============================================================================
# EXAMPLE 5: Complete Graph Scaling
# ============================================================================

def example_complete_graph_scaling():
    """Show how execution time scales with complete graphs."""
    print("\n" + "="*70)
    print("EXAMPLE 5: Scaling Analysis on Complete Graphs")
    print("="*70)
    
    import time
    
    print("\nFor complete graph K_n:")
    print("  Vertices: n")
    print("  Edges: n(n-1)/2")
    print("  Expected complexity: O(E log E) = O(n^2 log n)")
    
    print("\nTesting K_n for different n values:")
    print(f"\n{'n':<3} {'Vertices':<8} {'Edges':<8} {'Time (ms)':<10} {'E log E':<10}")
    print("-" * 50)
    
    for n in [5, 7, 10, 12]:
        # Create complete graph K_n
        g = Graph(n)
        import random
        random.seed(42)
        
        for i in range(n):
            for j in range(i + 1, n):
                weight = random.uniform(1, 10)
                g.add_edge(i, j, weight)
        
        edges = g.get_edge_count()
        
        # Time the algorithm
        start = time.time()
        mst = KruskalMST(g)
        mst.find_mst()
        duration = (time.time() - start) * 1000  # Convert to ms
        
        # Calculate theoretical E log E
        e_log_e = edges * (len(bin(edges)) - 2)  # Approximate log2
        
        print(f"{n:<3} {n:<8} {edges:<8} {duration:<10.3f} {e_log_e:<10}")
    
    print("\nObservation: Execution time grows roughly as E log E")
    print("This matches our O(E log E) theoretical complexity!")


# ============================================================================
# EXAMPLE 6: Handling Disconnected Graphs
# ============================================================================

def example_disconnected_graph():
    """Show how Kruskal handles disconnected graphs."""
    print("\n" + "="*70)
    print("EXAMPLE 6: Disconnected Graphs (Minimum Spanning Forest)")
    print("="*70)
    
    # Create disconnected graph: two components
    g = Graph(5)
    
    # Component 1: vertices 0, 1
    g.add_edge(0, 1, 1)
    
    # Component 2: vertices 2, 3, 4
    g.add_edge(2, 3, 2)
    g.add_edge(3, 4, 3)
    g.add_edge(2, 4, 5)
    
    print("\nCreated disconnected graph:")
    print("  Component 1: vertices 0-1 (1 edge)")
    print("  Component 2: vertices 2-3-4 (3 edges)")
    print("  No edges between components")
    
    # Run Kruskal
    mst = KruskalMST(g)
    result = mst.find_mst()
    
    print(f"\nKruskal Result:")
    print(f"  Edges in forest: {len(result['edges'])}")
    print(f"  Is spanning TREE: {result['is_connected']}")
    print(f"  Result is a spanning FOREST (multiple trees)")
    
    print(f"\nEdges in minimum spanning forest:")
    for weight, u, v in result['edges']:
        print(f"  ({u}, {v}): weight = {weight}")
    
    return g, mst


# ============================================================================
# MAIN: Run All Examples
# ============================================================================

def main():
    """Run all learning examples."""
    print("\n" + "█"*70)
    print("█" + " "*68 + "█")
    print("█" + "LEARNING EXAMPLES - UNDERSTANDING KRUSKAL".center(68) + "█")
    print("█" + " "*68 + "█")
    print("█"*70)
    
    # Run each example
    example_union_find()
    example_simple_graph()
    example_kruskal_simple()
    example_network_metrics()
    example_complete_graph_scaling()
    example_disconnected_graph()
    
    print("\n" + "█"*70)
    print("█" + "ALL EXAMPLES COMPLETED".ljust(69) + "█")
    print("█"*70 + "\n")
    
    print("Next steps:")
    print("  1. Modify these examples to understand each component better")
    print("  2. Create your own test graphs")
    print("  3. Use the code snippets in your report")
    print("  4. Refer to QUICK_START.md for writing your report")


if __name__ == "__main__":
    main()
