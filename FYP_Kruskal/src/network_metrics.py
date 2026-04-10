"""
Network Science Metrics
=======================
Calculate graph-theoretic and network properties.
Demonstrates Information Engineering depth for FYP evaluation.
"""

import math


class NetworkMetrics:
    """
    Calculate various network science metrics on original and MST graphs.
    """
    
    def __init__(self, original_graph, mst_edges, mst_weight):
        """
        Initialize metrics calculator.
        
        Args:
            original_graph: Original undirected graph
            mst_edges: List of (weight, u, v) tuples in MST
            mst_weight: Total weight of MST
        """
        self.original_graph = original_graph
        self.mst_edges = mst_edges
        self.mst_weight = mst_weight
        self.metrics = {}
    
    def calculate_degree_distribution(self):
        """
        Calculate vertex degree distribution.
        
        Returns:
            dict: Statistics on degree distribution
        """
        degrees = [0] * self.original_graph.get_vertex_count()
        
        for weight, u, v in self.original_graph.get_edges():
            degrees[u] += 1
            degrees[v] += 1
        
        degree_stats = {
            'min_degree': min(degrees) if degrees else 0,
            'max_degree': max(degrees) if degrees else 0,
            'avg_degree': sum(degrees) / len(degrees) if degrees else 0,
            'degrees': degrees
        }
        
        return degree_stats
    
    def calculate_density(self):
        """
        Calculate graph density.
        
        For undirected graph with V vertices and E edges:
        Density = 2*E / (V*(V-1))
        Range: [0, 1]
        
        Returns:
            float: Graph density
        """
        v = self.original_graph.get_vertex_count()
        e = self.original_graph.get_edge_count()
        
        if v <= 1:
            return 0.0
        
        max_edges = v * (v - 1) / 2
        density = e / max_edges if max_edges > 0 else 0
        
        return density
    
    def calculate_clustering_coefficient_vertex(self, vertex):
        """
        Calculate local clustering coefficient for a vertex.
        
        Measures how much neighbors of vertex are connected to each other.
        Range: [0, 1]
        
        Args:
            vertex (int): Vertex index
            
        Returns:
            float: Local clustering coefficient
        """
        neighbors = []
        for neighbor, _ in self.original_graph.adjacency[vertex]:
            neighbors.append(neighbor)
        
        k = len(neighbors)
        if k < 2:
            return 0.0
        
        # Count edges between neighbors
        edges_between = 0
        for i in range(len(neighbors)):
            for j in range(i + 1, len(neighbors)):
                if self.original_graph.is_connected(neighbors[i], neighbors[j]):
                    edges_between += 1
        
        # Maximum possible edges between k neighbors
        max_edges = k * (k - 1) / 2
        
        return edges_between / max_edges if max_edges > 0 else 0.0
    
    def calculate_avg_clustering_coefficient(self):
        """
        Calculate average clustering coefficient for entire graph.
        
        Returns:
            float: Average local clustering coefficient
        """
        coefficients = []
        for v in range(self.original_graph.get_vertex_count()):
            coeff = self.calculate_clustering_coefficient_vertex(v)
            coefficients.append(coeff)
        
        return sum(coefficients) / len(coefficients) if coefficients else 0.0
    
    @staticmethod
    def calculate_degree_distribution_static(graph):
        """
        Calculate degree distribution for a graph (static method).
        
        Args:
            graph: Graph object
            
        Returns:
            dict: Statistics on degree distribution
        """
        degrees = [0] * graph.get_vertex_count()
        
        for weight, u, v in graph.get_edges():
            degrees[u] += 1
            degrees[v] += 1
        
        degree_stats = {
            'min_degree': min(degrees) if degrees else 0,
            'max_degree': max(degrees) if degrees else 0,
            'avg_degree': sum(degrees) / len(degrees) if degrees else 0,
            'degrees': degrees
        }
        
        return degree_stats
    
    @staticmethod
    def calculate_density_static(graph):
        """
        Calculate graph density (static method).
        
        Args:
            graph: Graph object
            
        Returns:
            float: Graph density
        """
        v = graph.get_vertex_count()
        e = graph.get_edge_count()
        
        if v <= 1:
            return 0.0
        
        max_edges = v * (v - 1) / 2
        density = e / max_edges if max_edges > 0 else 0
        
        return density
    
    def calculate_shortest_paths(self, adjacency=None):
        """Calculate average shortest-path length using Dijkstra (weighted edges)."""
        import heapq

        if adjacency is None:
            adjacency = self.original_graph.adjacency

        v = self.original_graph.get_vertex_count()
        if v == 0:
            return 0.0

        total_path = 0.0
        count_paths = 0

        def dijkstra(start):
            distances = [math.inf] * v
            distances[start] = 0
            hq = [(0, start)]

            while hq:
                dist, u = heapq.heappop(hq)
                if dist > distances[u]:
                    continue

                for neighbor, w in adjacency[u]:
                    nd = dist + w
                    if nd < distances[neighbor]:
                        distances[neighbor] = nd
                        heapq.heappush(hq, (nd, neighbor))

            return distances

        for src in range(v):
            distances = dijkstra(src)
            for dst in range(v):
                if dst != src and distances[dst] != math.inf:
                    total_path += distances[dst]
                    count_paths += 1

        if count_paths == 0:
            return 0.0

        return total_path / count_paths

    def calculate_mst_metrics(self):
        """
        Calculate MST-specific metrics for comparison.
        
        Returns:
            dict: MST statistics
        """
        # Build MST adjacency structure
        mst_adj = {i: [] for i in range(self.original_graph.get_vertex_count())}
        mst_degrees = [0] * self.original_graph.get_vertex_count()
        
        for weight, u, v in self.mst_edges:
            mst_adj[u].append((v, weight))
            mst_adj[v].append((u, weight))
            mst_degrees[u] += 1
            mst_degrees[v] += 1
        
        mst_metrics = {
            'total_weight': self.mst_weight,
            'num_edges': len(self.mst_edges),
            'avg_degree': sum(mst_degrees) / len(mst_degrees) if mst_degrees else 0,
            'max_degree': max(mst_degrees) if mst_degrees else 0,
            'degree_distribution': mst_degrees,
            'avg_shortest_path_length': self.calculate_shortest_paths(mst_adj)
        }
        
        return mst_metrics
    
    def print_all_metrics(self):
        """Print comprehensive network metrics."""
        print(f"\n{'='*70}")
        print(f"NETWORK METRICS - ORIGINAL GRAPH vs MST")
        print(f"{'='*70}")
        
        # Original graph metrics
        print(f"\n{'ORIGINAL GRAPH':-^70}")
        print(f"  Vertices: {self.original_graph.get_vertex_count()}")
        print(f"  Edges: {self.original_graph.get_edge_count()}")
        
        degree_stats = self.calculate_degree_distribution()
        print(f"\n  Degree Statistics:")
        print(f"    Min degree: {degree_stats['min_degree']}")
        print(f"    Max degree: {degree_stats['max_degree']}")
        print(f"    Avg degree: {degree_stats['avg_degree']:.3f}")
        
        density = self.calculate_density()
        print(f"\n  Density: {density:.4f}")
        
        clustering = self.calculate_avg_clustering_coefficient()
        print(f"  Avg Clustering Coefficient: {clustering:.4f}")

        # Average path length
        avg_path_original = self.calculate_shortest_paths()
        print(f"  Avg Shortest Path Length (weighted): {avg_path_original:.4f}")
        
        # MST metrics
        print(f"\n{'MINIMUM SPANNING TREE':-^70}")
        mst_metrics = self.calculate_mst_metrics()
        print(f"  Total Weight: {mst_metrics['total_weight']:.2f}")
        print(f"  Edges: {mst_metrics['num_edges']}")
        print(f"  Avg Degree: {mst_metrics['avg_degree']:.3f}")
        print(f"  Avg Shortest Path Length (MST): {mst_metrics['avg_shortest_path_length']:.4f}")
        
        # Comparison
        print(f"\n{'COMPARISON':-^70}")
        edge_reduction = (1 - mst_metrics['num_edges'] / self.original_graph.get_edge_count()) * 100
        weight_comparison = mst_metrics['total_weight']
        
        print(f"  Edge reduction: {edge_reduction:.1f}%")
        print(f"  (From {self.original_graph.get_edge_count()} to {mst_metrics['num_edges']} edges)")
        print(f"  Total weight: {weight_comparison:.2f}")
        print(f"  Avg path length change: {avg_path_original:.4f} -> {mst_metrics['avg_shortest_path_length']:.4f}")
        print(f"{'='*70}\n")
