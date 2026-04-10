"""
Visualization Module
====================
Create publication-quality visualizations of graphs and MSTs.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
from matplotlib.patches import FancyBboxPatch


class GraphVisualizer:
    """
    Visualize graphs and MSTs with high-quality plots.
    """
    
    def __init__(self, output_dir="output"):
        """
        Initialize visualizer.
        
        Args:
            output_dir (str): Directory to save output figures
        """
        self.output_dir = output_dir
        plt.style.use('seaborn-v0_8-darkgrid')
    
    def visualize_graph_and_mst(self, graph, mst_edges, title="Graph and MST", 
                                figsize=(14, 6), filename=None):
        """
        Create side-by-side visualization of original graph and MST.
        
        Args:
            graph: Original graph
            mst_edges: List of (weight, u, v) in MST
            title: Title for the figure
            figsize: Figure size (width, height)
            filename: Filename to save (if None, doesn't save)
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize)
        
        # Create NetworkX graphs
        G_original = nx.Graph()
        G_mst = nx.Graph()
        
        # Add vertices
        for v in range(graph.get_vertex_count()):
            G_original.add_node(v)
            G_mst.add_node(v)
        
        # Add edges to original graph
        edge_labels_original = {}
        for weight, u, v in graph.get_edges():
            G_original.add_edge(u, v, weight=weight)
            edge_labels_original[(u, v)] = f"{weight:.1f}"
        
        # Add edges to MST
        edge_labels_mst = {}
        mst_edge_set = set()
        for weight, u, v in mst_edges:
            G_mst.add_edge(u, v, weight=weight)
            edge_labels_mst[(min(u,v), max(u,v))] = f"{weight:.1f}"
            mst_edge_set.add((min(u,v), max(u,v)))
        
        # Use consistent layout (spring layout)
        pos = nx.spring_layout(G_original, seed=42, k=2, iterations=50)
        
        # Plot original graph
        nx.draw_networkx_nodes(G_original, pos, node_color='lightblue', 
                               node_size=500, ax=ax1)
        nx.draw_networkx_labels(G_original, pos, font_size=10, ax=ax1)
        nx.draw_networkx_edges(G_original, pos, width=1.5, alpha=0.6, ax=ax1)
        nx.draw_networkx_edge_labels(G_original, pos, edge_labels_original, 
                                     font_size=8, ax=ax1)
        
        ax1.set_title(f"Original Graph\nVertices: {graph.get_vertex_count()}, "
                      f"Edges: {graph.get_edge_count()}", fontsize=12, fontweight='bold')
        ax1.axis('off')
        
        # Plot MST
        nx.draw_networkx_nodes(G_mst, pos, node_color='lightgreen', 
                               node_size=500, ax=ax2)
        nx.draw_networkx_labels(G_mst, pos, font_size=10, ax=ax2)
        
        # Draw MST edges in different color
        mst_edges_list = [(u, v) for u, v in G_mst.edges()]
        nx.draw_networkx_edges(G_mst, pos, edgelist=mst_edges_list, 
                               width=2.5, edge_color='red', ax=ax2)
        
        nx.draw_networkx_edge_labels(G_mst, pos, edge_labels_mst, 
                                     font_size=8, ax=ax2)
        
        total_mst_weight = sum(weight for weight, _, _ in mst_edges)
        ax2.set_title(f"Minimum Spanning Tree\nEdges: {len(mst_edges)}, "
                      f"Total Weight: {total_mst_weight:.2f}", 
                      fontsize=12, fontweight='bold')
        ax2.axis('off')
        
        fig.suptitle(title, fontsize=14, fontweight='bold', y=0.98)
        plt.tight_layout()
        
        if filename:
            plt.savefig(f"{self.output_dir}/{filename}", dpi=300, bbox_inches='tight')
            print(f"Saved: {self.output_dir}/{filename}")

        plt.show()
        return fig
    
    def visualize_mst_only(self, graph, mst_edges, title="Minimum Spanning Tree", 
                          figsize=(10, 8), filename=None):
        """
        Create detailed visualization of MST only.
        
        Args:
            graph: Original graph
            mst_edges: List of (weight, u, v) in MST
            title: Title for the figure
            figsize: Figure size
            filename: Filename to save
        """
        fig, ax = plt.subplots(figsize=figsize)
        
        G = nx.Graph()
        for v in range(graph.get_vertex_count()):
            G.add_node(v)
        
        edge_labels = {}
        for weight, u, v in mst_edges:
            G.add_edge(u, v, weight=weight)
            edge_labels[(u, v)] = f"{weight:.2f}"
        
        pos = nx.spring_layout(G, seed=42, k=2.5, iterations=50)
        
        # Draw nodes
        nx.draw_networkx_nodes(G, pos, node_color='#FF6B6B', 
                               node_size=800, ax=ax, alpha=0.9)
        
        # Draw edges
        nx.draw_networkx_edges(G, pos, width=3, edge_color='#4ECDC4', 
                               ax=ax, alpha=0.8)
        
        # Draw labels
        nx.draw_networkx_labels(G, pos, font_size=12, font_weight='bold', ax=ax)
        nx.draw_networkx_edge_labels(G, pos, edge_labels, font_size=10, ax=ax)
        
        total_weight = sum(weight for weight, _, _ in mst_edges)
        
        # Add info box
        info_text = f"Vertices: {graph.get_vertex_count()}\n" \
                    f"Edges: {len(mst_edges)}\n" \
                    f"Total Weight: {total_weight:.2f}"
        
        props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
        ax.text(0.02, 0.98, info_text, transform=ax.transAxes, 
                fontsize=11, verticalalignment='top', bbox=props, 
                family='monospace')
        
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        ax.axis('off')
        
        plt.tight_layout()
        
        if filename:
            plt.savefig(f"{self.output_dir}/{filename}", dpi=300, bbox_inches='tight')
            print(f"Saved: {self.output_dir}/{filename}")

        plt.show()
        return fig
    
    def plot_weight_distribution(self, graph, mst_edges=None, filename=None):
        """
        Plot distribution of edge weights in original graph vs MST.
        
        Args:
            graph: Original graph
            mst_edges: List of (weight, u, v) in MST
            filename: Filename to save
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        original_weights = [weight for weight, _, _ in graph.get_edges()]
        
        ax.hist(original_weights, bins=20, alpha=0.7, label='Original Graph', 
                color='steelblue', edgecolor='black')
        
        if mst_edges:
            mst_weights = [weight for weight, _, _ in mst_edges]
            ax.hist(mst_weights, bins=20, alpha=0.7, label='MST', 
                    color='coral', edgecolor='black')
        
        ax.set_xlabel('Edge Weight', fontsize=11)
        ax.set_ylabel('Frequency', fontsize=11)
        ax.set_title('Edge Weight Distribution', fontsize=12, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if filename:
            plt.savefig(f"{self.output_dir}/{filename}", dpi=300, bbox_inches='tight')
            print(f"Saved: {self.output_dir}/{filename}")

        plt.show()
        return fig
    
    def plot_scaling_analysis(self, data_points, filename=None):
        """
        Plot algorithm scaling analysis (time complexity).
        
        Args:
            data_points: List of (graph_size, execution_time) tuples
            filename: Filename to save
        """
        if not data_points:
            print("No data points provided")
            return
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        sizes = [x[0] for x in data_points]
        times = [x[1] for x in data_points]
        
        ax.scatter(sizes, times, s=100, alpha=0.6, color='#2E86AB', 
                   label='Actual Time')
        ax.plot(sizes, times, '--', alpha=0.5, color='#2E86AB')
        
        # Plot theoretical O(E log E) curve
        if len(sizes) > 1:
            min_size = min(sizes)
            max_size = max(sizes)
            theoretical_sizes = range(min_size, max_size + 1)
            # Normalize to first point
            first_time = times[0]
            first_size = sizes[0]
            theoretical_times = [first_time * (s / first_size) * np.log(s / first_size) 
                               for s in theoretical_sizes]
            ax.plot(theoretical_sizes, theoretical_times, '--', 
                   label='O(E log E) theoretical', color='orange', linewidth=2)
        
        ax.set_xlabel('Graph Size (number of edges)', fontsize=11)
        ax.set_ylabel('Execution Time (milliseconds)', fontsize=11)
        ax.set_title('Kruskal Algorithm: Scaling Analysis', fontsize=12, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if filename:
            plt.savefig(f"{self.output_dir}/{filename}", dpi=300, bbox_inches='tight')
            print(f"✓ Saved: {self.output_dir}/{filename}")
        
        plt.show()
        return fig


import numpy as np  # Add this at the top of imports
