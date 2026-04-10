"""
Union-Find (Disjoint Set Union) Data Structure
===============================================
Critical component for Kruskal's algorithm.
Enables efficient cycle detection during MST construction.

Time Complexity:
- With path compression and union by rank: O(α(n)) per operation
- where α is the inverse Ackermann function (practically constant)
"""


class UnionFind:
    """
    Implements Union-Find data structure with path compression and union by rank.
    These optimizations reduce amortized time complexity to nearly O(1).
    """
    
    def __init__(self, n, use_path_compression=True):
        """
        Initialize Union-Find structure with n elements.
        
        Args:
            n (int): Number of vertices/elements
            use_path_compression (bool): Whether to use path compression optimization
        """
        self.parent = list(range(n))  # Each element is initially its own parent
        self.rank = [0] * n            # Rank for union by rank optimization
        self.size = [1] * n            # Size of each component
        
        # Performance tracking for complexity analysis
        self.use_path_compression = use_path_compression
        self.find_count = 0            # Number of find operations
        self.path_compression_count = 0  # Number of path compressions performed
        self.union_count = 0           # Number of union operations
    
    def find(self, x):
        """
        Find the root/representative of the set containing element x.
        Uses path compression to flatten the tree structure.
        
        Args:
            x (int): Element to find
            
        Returns:
            int: Root of the set containing x
            
        Complexity: O(α(n)) amortized with path compression, O(log n) without
        """
        self.find_count += 1
        
        if self.use_path_compression:
            if self.parent[x] != x:
                # Path compression: make x point directly to root
                original_parent = self.parent[x]
                self.parent[x] = self.find(self.parent[x])
                if self.parent[x] != original_parent:
                    self.path_compression_count += 1
            return self.parent[x]
        else:
            # No path compression - traverse to root
            root = x
            while self.parent[root] != root:
                root = self.parent[root]
            return root
    
    def union(self, x, y):
        """
        Union the sets containing elements x and y.
        Uses union by rank to keep tree depth minimal.
        
        Args:
            x (int): Element from first set
            y (int): Element from second set
            
        Returns:
            bool: True if union was performed, False if already in same set
                  (Useful for cycle detection in Kruskal's algorithm)
            
        Complexity: O(α(n)) amortized
        """
        self.union_count += 1
        
        root_x = self.find(x)
        root_y = self.find(y)
        
        if root_x == root_y:
            # Already in same set - would create a cycle
            return False
        
        # Union by rank: attach smaller tree under larger tree
        if self.rank[root_x] < self.rank[root_y]:
            self.parent[root_x] = root_y
            self.size[root_y] += self.size[root_x]
        elif self.rank[root_x] > self.rank[root_y]:
            self.parent[root_y] = root_x
            self.size[root_x] += self.size[root_y]
        else:
            # Equal rank: arbitrarily choose one as parent
            self.parent[root_y] = root_x
            self.size[root_x] += self.size[root_y]
            self.rank[root_x] += 1
        
        return True
    
    def is_connected(self, x, y):
        """
        Check if two elements are in the same set.
        
        Args:
            x (int): First element
            y (int): Second element
            
        Returns:
            bool: True if in same set, False otherwise
        """
        return self.find(x) == self.find(y)
    
    def get_components(self):
        """
        Get all connected components.
        
        Returns:
            dict: Mapping from root to list of elements in that component
        """
        components = {}
        for i in range(len(self.parent)):
            root = self.find(i)
            if root not in components:
                components[root] = []
            components[root].append(i)
        return components
    
    def get_performance_stats(self):
        """
        Get performance statistics for complexity analysis.
        
        Returns:
            dict: Performance metrics
        """
        return {
            'find_operations': self.find_count,
            'path_compressions': self.path_compression_count,
            'union_operations': self.union_count,
            'path_compression_ratio': self.path_compression_count / self.find_count if self.find_count > 0 else 0,
            'use_path_compression': self.use_path_compression
        }
