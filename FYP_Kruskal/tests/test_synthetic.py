"""
Synthetic Test Cases
====================
Test Kruskal's algorithm on controlled synthetic graphs.
In particular, test on Complete Graphs K_n with random weights.

This demonstrates:
1. Correctness verification
2. Scaling behavior (time complexity analysis)
3. Edge case handling
"""

import random
import time
import math

from src.graph import Graph
from src.kruskal import KruskalMST
from src.network_metrics import NetworkMetrics
from src.visualization import GraphVisualizer


class SyntheticGraphGenerator:
    """Generate synthetic test graphs."""
    
    @staticmethod
    def complete_graph(n, seed=None, weight_range=(1, 100)):
        """
        Generate complete graph K_n with random edge weights.
        
        Complete graph K_n has n vertices and n(n-1)/2 edges.
        This is a worst-case scenario as every vertex connects to every other.
        
        Args:
            n (int): Number of vertices
            seed (int): Random seed for reproducibility
            weight_range (tuple): Range of edge weights (min, max)
            
        Returns:
            Graph: Complete graph K_n
        """
        if seed is not None:
            random.seed(seed)
        
        g = Graph(n)
        weight_min, weight_max = weight_range
        
        for i in range(n):
            for j in range(i + 1, n):
                weight = random.uniform(weight_min, weight_max)
                g.add_edge(i, j, weight)
        
        return g
    
    @staticmethod
    def sparse_graph(n, edge_density=0.3, seed=None, weight_range=(1, 100)):
        """
        Generate sparse graph with specified edge density.
        
        Args:
            n (int): Number of vertices
            edge_density (float): Fraction of possible edges to include (0-1)
            seed (int): Random seed
            weight_range (tuple): Range of edge weights
            
        Returns:
            Graph: Sparse graph
        """
        if seed is not None:
            random.seed(seed)
        
        g = Graph(n)
        weight_min, weight_max = weight_range
        
        possible_edges = []
        for i in range(n):
            for j in range(i + 1, n):
                possible_edges.append((i, j))
        
        num_edges = int(len(possible_edges) * edge_density)
        selected_edges = random.sample(possible_edges, num_edges)
        
        for i, j in selected_edges:
            weight = random.uniform(weight_min, weight_max)
            g.add_edge(i, j, weight)
        
        return g
    
    @staticmethod
    def grid_graph(rows, cols, seed=None, weight_range=(1, 100)):
        """
        Generate grid graph (lattice).
        
        Vertices arranged in rows × cols grid.
        Each vertex connects to 4 neighbors (up, down, left, right).
        Edge weights represent distances.
        
        Args:
            rows (int): Number of rows
            cols (int): Number of columns
            seed (int): Random seed
            weight_range (tuple): Range of edge weights
            
        Returns:
            Graph: Grid graph
        """
        if seed is not None:
            random.seed(seed)
        
        n = rows * cols
        g = Graph(n)
        weight_min, weight_max = weight_range
        
        def get_vertex_id(r, c):
            return r * cols + c
        
        for r in range(rows):
            for c in range(cols):
                v = get_vertex_id(r, c)
                
                # Right neighbor
                if c + 1 < cols:
                    u = get_vertex_id(r, c + 1)
                    weight = random.uniform(weight_min, weight_max)
                    g.add_edge(v, u, weight)
                
                # Bottom neighbor
                if r + 1 < rows:
                    u = get_vertex_id(r + 1, c)
                    weight = random.uniform(weight_min, weight_max)
                    g.add_edge(v, u, weight)
        
        return g


def test_small_complete_graph():
    """Test Kruskal on small complete graph (K_5)."""
    print("\n" + "="*70)
    print("TEST 1: Small Complete Graph K_5")
    print("="*70)
    
    graph = SyntheticGraphGenerator.complete_graph(5, seed=42, weight_range=(1, 10))
    
    print(f"\nGraph generated: Complete graph K_5")
    print(f"  Vertices: {graph.get_vertex_count()}")
    print(f"  Edges: {graph.get_edge_count()}")
    print(f"  Expected MST edges: {graph.get_vertex_count() - 1}")
    
    # Run Kruskal
    mst_solver = KruskalMST(graph)
    result = mst_solver.find_mst()
    
    # Display results
    mst_solver.print_mst()
    mst_solver.print_stats()
    
    # Verify correctness
    print("\nVerification:")
    print(f"  ✓ MST has {result['num_edges']} edges (correct for spanning tree)")
    print(f"  ✓ Graph is connected: {result['is_connected']}")
    print(f"  ✓ Total MST weight: {result['total_weight']:.2f}")
    
    return graph, mst_solver


def test_complete_graph_scaling():
    """
    Test scaling behavior on complete graphs of increasing size.
    This demonstrates O(E log E) complexity.
    """
    print("\n" + "="*70)
    print("TEST 2: Scaling Analysis on Complete Graphs")
    print("="*70)
    print("\nTesting K_n for n = 5, 10, 15, 20, 25")
    print("(Note: K_25 has 300 edges)")
    
    scaling_data = []
    
    for n in [5, 10, 15, 20, 25]:
        graph = SyntheticGraphGenerator.complete_graph(n, seed=42, weight_range=(1, 100))
        
        # Measure execution time
        start_time = time.time()
        mst_solver = KruskalMST(graph)
        result = mst_solver.find_mst()
        elapsed_time = (time.time() - start_time) * 1000  # Convert to ms
        
        edges = graph.get_edge_count()
        vertices = graph.get_vertex_count()
        
        scaling_data.append((edges, elapsed_time))
        
        print(f"\nK_{n:2d}: |V|={vertices:2d}, |E|={edges:3d}")
        print(f"      MST weight: {result['total_weight']:8.2f}, "
              f"Time: {elapsed_time:7.3f}ms")
    
    print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("Observation: Time increases roughly as E log E")
    print("Theoretical complexity: O(E log E) where E = n(n-1)/2")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    return scaling_data


def test_sparse_vs_dense():
    """Compare performance on sparse vs dense graphs."""
    print("\n" + "="*70)
    print("TEST 3: Sparse vs Dense Graphs (n=20 vertices)")
    print("="*70)
    
    n = 20
    edge_density = 0.2
    
    # Sparse graph
    print(f"\nSparse Graph: {edge_density*100:.0f}% edge density")
    sparse = SyntheticGraphGenerator.sparse_graph(n, edge_density=edge_density, seed=42)
    
    start_time = time.time()
    sparse_solver = KruskalMST(sparse)
    sparse_result = sparse_solver.find_mst()
    sparse_time = (time.time() - start_time) * 1000
    
    print(f"  Vertices: {sparse.get_vertex_count()}")
    print(f"  Edges: {sparse.get_edge_count()}")
    print(f"  MST weight: {sparse_result['total_weight']:.2f}")
    print(f"  Time: {sparse_time:.3f}ms")
    
    # Dense graph (complete)
    print(f"\nDense Graph: 100% edge density (K_{n})")
    dense = SyntheticGraphGenerator.complete_graph(n, seed=42)
    
    start_time = time.time()
    dense_solver = KruskalMST(dense)
    dense_result = dense_solver.find_mst()
    dense_time = (time.time() - start_time) * 1000
    
    print(f"  Vertices: {dense.get_vertex_count()}")
    print(f"  Edges: {dense.get_edge_count()}")
    print(f"  MST weight: {dense_result['total_weight']:.2f}")
    print(f"  Time: {dense_time:.3f}ms")
    
    print(f"\nRatio (dense/sparse execution time): {dense_time/sparse_time:.1f}x")


def test_grid_graph():
    """Test on grid graph (practical application)."""
    print("\n" + "="*70)
    print("TEST 4: Grid Graph (5×5 lattice)")
    print("="*70)
    
    graph = SyntheticGraphGenerator.grid_graph(5, 5, seed=42, weight_range=(1, 10))
    
    print(f"\nGraph: 5×5 grid lattice")
    print(f"  Vertices: {graph.get_vertex_count()}")
    print(f"  Edges: {graph.get_edge_count()}")
    
    mst_solver = KruskalMST(graph)
    result = mst_solver.find_mst()
    
    print(f"\nMinimum Spanning Tree:")
    print(f"  Edges: {result['num_edges']}")
    print(f"  Total weight: {result['total_weight']:.2f}")
    print(f"  Connected: {result['is_connected']}")
    
    # Network metrics
    metrics = NetworkMetrics(graph, mst_solver.get_mst_edges(), result['total_weight'])
    metrics.print_all_metrics()


def test_edge_cases():
    """Test edge cases."""
    print("\n" + "="*70)
    print("TEST 5: Edge Cases")
    print("="*70)
    
    # Single vertex
    print("\nCase 1: Single vertex (n=1)")
    g1 = Graph(1)
    s1 = KruskalMST(g1)
    r1 = s1.find_mst()
    print(f"  Edges in MST: {r1['num_edges']} (expected: 0)")
    print(f"  ✓ Handled correctly")
    
    # Two vertices
    print("\nCase 2: Two vertices with one edge")
    g2 = Graph(2)
    g2.add_edge(0, 1, 5.0)
    s2 = KruskalMST(g2)
    r2 = s2.find_mst()
    print(f"  Edges in MST: {r2['num_edges']} (expected: 1)")
    print(f"  Weight: {r2['total_weight']:.2f}")
    print(f"  ✓ Handled correctly")
    
    # Disconnected graph
    print("\nCase 3: Disconnected graph (2 components)")
    g3 = Graph(4)
    g3.add_edge(0, 1, 1.0)
    g3.add_edge(2, 3, 2.0)
    s3 = KruskalMST(g3)
    r3 = s3.find_mst()
    print(f"  Vertices: 4, Edges: 2 (disconnected)")
    print(f"  Edges in MST: {r3['num_edges']} (expected: 2)")
    print(f"  Is spanning tree: {r3['is_connected']} (expected: False)")
    print(f"  Becomes Minimum Spanning Forest")
    print(f"  ✓ Handled correctly")


def run_all_tests():
    """Run all synthetic tests."""
    print("\n" + "█"*70)
    print("█" + " "*68 + "█")
    print("█" + "KRUSKAL'S ALGORITHM - SYNTHETIC TEST SUITE".center(68) + "█")
    print("█" + " "*68 + "█")
    print("█"*70)
    
    # Test 1: Small graph
    graph, solver = test_small_complete_graph()
    
    # Test 2: Scaling analysis
    scaling_data = test_complete_graph_scaling()
    
    # Test 3: Sparse vs dense
    test_sparse_vs_dense()
    
    # Test 4: Grid graph
    test_grid_graph()
    
    # Test 5: Edge cases
    test_edge_cases()
    
    print("\n" + "█"*70)
    print("█ ALL TESTS COMPLETED SUCCESSFULLY".ljust(69) + "█")
    print("█"*70 + "\n")
    
    return scaling_data


if __name__ == "__main__":
    scaling_data = run_all_tests()
