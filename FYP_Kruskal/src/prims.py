"""
Prim's Minimum Spanning Tree Algorithm
======================================
Alternative MST algorithm using priority queues.
Time complexity: O(E + V log V) with binary heap.
"""

import heapq
from src.graph import Graph


class PrimsMST:
    """Prim's algorithm implementation using priority queue."""

    def __init__(self, graph):
        self.graph = graph
        self.V = graph.get_vertex_count()
        self.edges = graph.edges

    def find_mst(self, start_vertex=0):
        """
        Find MST using Prim's algorithm.

        Args:
            start_vertex: Starting vertex for the algorithm

        Returns:
            List of (u, v, weight) tuples representing MST edges
        """
        if self.V == 0:
            return []

        # Priority queue: (weight, vertex)
        pq = []
        # Track visited vertices
        visited = [False] * self.V
        # Track parent of each vertex in MST
        parent = [-1] * self.V
        # Track minimum weight to reach each vertex
        key = [float('inf')] * self.V

        # Start from given vertex
        key[start_vertex] = 0
        heapq.heappush(pq, (0, start_vertex))

        mst_edges = []

        while not all(visited):
            if not pq:
                # Move to the next disconnected component
                next_vertex = next(i for i, seen in enumerate(visited) if not seen)
                key[next_vertex] = 0
                heapq.heappush(pq, (0, next_vertex))

            # Get vertex with minimum key
            weight, u = heapq.heappop(pq)

            if visited[u]:
                continue

            visited[u] = True

            # Add edge to MST if not root
            if parent[u] != -1:
                mst_edges.append((parent[u], u, weight))

            # Update adjacent vertices
            for v, w in self.graph.adjacency[u]:
                if not visited[v] and w < key[v]:
                    key[v] = w
                    parent[v] = u
                    heapq.heappush(pq, (w, v))

        return mst_edges

    def get_mst_weight(self, mst_edges=None):
        """Calculate total weight of MST."""
        if mst_edges is None:
            mst_edges = self.find_mst()
        return sum(w for _, _, w in mst_edges)


def compare_with_kruskal(graph, kruskal_mst):
    """
    Compare Prim's algorithm with Kruskal's on the same graph.

    Args:
        graph: Graph object
        kruskal_mst: MST edges from Kruskal's algorithm

    Returns:
        Dictionary with comparison results
    """
    import time

    # Time Kruskal (already computed)
    kruskal_weight = sum(w for _, _, w in kruskal_mst)

    # Time Prim's
    prims = PrimsMST(graph)
    start_time = time.time()
    prims_mst = prims.find_mst()
    prims_time = time.time() - start_time
    prims_weight = prims.get_mst_weight(prims_mst)

    # Verify same weight
    weight_match = abs(kruskal_weight - prims_weight) < 1e-6

    return {
        'kruskal_weight': kruskal_weight,
        'prims_weight': prims_weight,
        'prims_time': prims_time,
        'weights_match': weight_match,
        'prims_edges': len(prims_mst),
        'kruskal_edges': len(kruskal_mst)
    }