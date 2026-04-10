"""
Graph Data Structure
====================
Represents an undirected weighted graph using an edge list representation.
"""


class Graph:
    """
    Undirected weighted graph using edge list representation.
    
    Suitable for Kruskal's algorithm as it operates on edges directly.
    """
    
    def __init__(self, num_vertices, directed=False):
        """
        Initialize graph.
        
        Args:
            num_vertices (int): Number of vertices in the graph
            directed (bool): Whether graph is directed (default: False for undirected)
        """
        self.num_vertices = num_vertices
        self.num_edges = 0
        self.edges = []  # List of (weight, u, v) tuples
        self.directed = directed
        self.vertices = list(range(num_vertices))
        
        # For convenience: store adjacency for some operations
        self.adjacency = {i: [] for i in range(num_vertices)}
    
    def add_edge(self, u, v, weight):
        """
        Add an undirected edge to the graph.
        
        Args:
            u (int): First vertex
            v (int): Second vertex
            weight (float): Edge weight (cost/distance)
            
        Raises:
            ValueError: If vertices are out of range
        """
        if u >= self.num_vertices or v >= self.num_vertices or u < 0 or v < 0:
            raise ValueError(f"Vertex indices must be in range [0, {self.num_vertices-1}]")
        
        # Store edge systematically: (weight, smaller_vertex, larger_vertex)
        # This helps avoid storing duplicate edges
        self.edges.append((weight, min(u, v), max(u, v)))
        self.num_edges += 1
        
        # Update adjacency list
        self.adjacency[u].append((v, weight))
        if not self.directed and u != v:
            self.adjacency[v].append((u, weight))
    
    def get_edges(self):
        """
        Get all edges in the graph.
        
        Returns:
            list: List of (weight, u, v) tuples
        """
        return self.edges
    
    def get_sorted_edges(self):
        """
        Get edges sorted by weight (ascending).
        Essential for Kruskal's algorithm.
        
        Returns:
            list: Edges sorted by weight
        """
        return sorted(self.edges, key=lambda x: x[0])
    
    def get_edge_count(self):
        """Get total number of edges."""
        return self.num_edges
    
    def get_vertex_count(self):
        """Get total number of vertices."""
        return self.num_vertices
    
    def is_connected(self, u, v):
        """
        Check if there's an edge between u and v.
        
        Args:
            u (int): First vertex
            v (int): Second vertex
            
        Returns:
            bool: True if edge exists
        """
        for neighbor, _ in self.adjacency[u]:
            if neighbor == v:
                return True
        return False
    
    def __repr__(self):
        return (f"Graph(vertices={self.num_vertices}, edges={self.num_edges}, "
                f"directed={self.directed})")
