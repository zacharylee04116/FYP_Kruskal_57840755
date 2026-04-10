"""
Kruskal's Minimum Spanning Tree Algorithm
==========================================

Algorithm: Greedy approach to find MST in an undirected weighted graph
Time Complexity: O(E log E) where E is number of edges
  - Sorting edges: O(E log E)
  - Union-Find operations: O(E α(V)) ≈ O(E) where α is inverse Ackermann
  - Dominant factor: Edge sorting
  
Space Complexity: O(V + E) for storing graph and MST

Key Insight: 
  Kruskal processes edges in order of increasing weight.
  For each edge, if it connects two different components (no cycle),
  add it to MST. Stop when we have V-1 edges.

Why it works (Greedy Choice Property):
  At each step, we pick the minimum weight edge that doesn't create a cycle.
  This is safe because any MST must include this edge if available.
"""

from .union_find import UnionFind


class KruskalMST:
    """
    Kruskal's algorithm implementation for finding Minimum Spanning Tree.
    """
    
    def __init__(self, graph, use_path_compression=True):
        """
        Initialize Kruskal MST solver.
        
        Args:
            graph: Graph object with vertices and edges
            use_path_compression: Whether to use path compression in Union-Find
        """
        self.graph = graph
        self.use_path_compression = use_path_compression
        self.mst_edges = []
        self.mst_weight = 0
        self.num_components = graph.get_vertex_count()
        self.execution_stats = {}
    
    def find_mst(self):
        """
        Find the Minimum Spanning Tree using Kruskal's algorithm.
        
        Algorithm Steps:
        1. Sort all edges by weight (O(E log E))
        2. Initialize Union-Find structure
        3. For each edge in sorted order:
           - If endpoints are in different components, add to MST
           - Otherwise, skip (would create cycle)
        4. Continue until V-1 edges are added
        
        Returns:
            dict: Contains MST information
                  - 'edges': List of (weight, u, v) in MST
                  - 'total_weight': Sum of all edge weights
                  - 'num_edges': Number of edges (should be V-1 for connected graph)
        """
        # Step 1: Sort edges by weight
        sorted_edges = self.graph.get_sorted_edges()
        
        # Step 2: Initialize Union-Find
        uf = UnionFind(self.graph.get_vertex_count(), use_path_compression=self.use_path_compression)
        
        # Step 3: Process edges
        self.mst_edges = []
        self.mst_weight = 0
        edges_examined = 0
        cycles_avoided = 0
        
        for weight, u, v in sorted_edges:
            edges_examined += 1
            
            # Check if adding this edge would create a cycle
            if not uf.is_connected(u, v):
                # Different components - safe to add
                uf.union(u, v)
                self.mst_edges.append((weight, u, v))
                self.mst_weight += weight
                
                # Stop when we have V-1 edges (MST complete)
                if len(self.mst_edges) == self.graph.get_vertex_count() - 1:
                    break
            else:
                # Same component - would create cycle
                cycles_avoided += 1
        
        # Store execution statistics for analysis
        uf_stats = uf.get_performance_stats()
        self.execution_stats = {
            'edges_examined': edges_examined,
            'cycles_avoided': cycles_avoided,
            'mst_edges_count': len(self.mst_edges),
            'is_spanning_tree': len(self.mst_edges) == self.graph.get_vertex_count() - 1,
            'components_final': len(uf.get_components()),
            'union_find_stats': uf_stats
        }
        
        return {
            'edges': self.mst_edges,
            'total_weight': self.mst_weight,
            'num_edges': len(self.mst_edges),
            'is_connected': len(self.mst_edges) == self.graph.get_vertex_count() - 1
        }
    
    def get_mst_edges(self):
        """Get the edges in the MST."""
        return self.mst_edges
    
    def get_mst_weight(self):
        """Get total weight of the MST."""
        return self.mst_weight
    
    def get_stats(self):
        """
        Get execution statistics.
        
        Returns:
            dict: Statistics about the algorithm execution
        """
        return self.execution_stats
    
    def print_mst(self):
        """Print MST edges in human-readable format."""
        print(f"\n{'='*60}")
        print(f"Minimum Spanning Tree (Kruskal's Algorithm)")
        print(f"{'='*60}")
        print(f"\nEdges in MST:")
        for i, (weight, u, v) in enumerate(self.mst_edges, 1):
            print(f"  {i}. Edge ({u}, {v}): weight = {weight:.2f}")
        
        print(f"\n{'-'*60}")
        print(f"Total MST Weight: {self.mst_weight:.2f}")
        print(f"Number of Edges: {len(self.mst_edges)} (Expected: {self.graph.get_vertex_count() - 1})")
        print(f"Is Connected Graph: {self.execution_stats.get('is_spanning_tree', False)}")
        print(f"{'='*60}\n")
    
    def print_stats(self):
        """Print execution statistics."""
        print(f"\nExecution Statistics:")
        print(f"  Edges examined: {self.execution_stats.get('edges_examined', 0)}")
        print(f"  Cycles avoided: {self.execution_stats.get('cycles_avoided', 0)}")
        print(f"  Final components: {self.execution_stats.get('components_final', 0)}")
