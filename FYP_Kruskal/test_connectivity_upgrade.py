#!/usr/bin/env python3
"""
Connectivity Upgrade Test
=========================
Test how increasing edge count affects graph connectivity.
Shows handling of sparse data problems.

Part 1 (for demo): Connectivity analysis across different route counts.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.airline_data import load_openflights_airports, load_openflights_routes, build_airline_graph
from src.kruskal import KruskalMST
from src.union_find import UnionFind


def count_components(num_vertices, edges):
    """Count connected components using Union-Find."""
    uf = UnionFind(num_vertices)
    for weight, u, v in edges:
        uf.union(u, v)
    return len(uf.get_components())


def test_connectivity(edge_counts):
    """Test connectivity at different edge counts."""
    print("CONNECTIVITY UPGRADE TEST")
    print("=" * 50)
    print("Part 1: Connectivity Analysis")
    print("Note: Only airports with at least one route are included as vertices.")
    print("      Isolated airports (zero routes) are excluded from the graph.")
    print("      This does NOT guarantee one connected network.")
    print("      Remaining airports can still form multiple disconnected route clusters.")

    # Load data
    data_dir = Path(__file__).parent / 'data'
    airports_file = data_dir / 'airports.dat'
    routes_file = data_dir / 'routes.dat'

    if not airports_file.exists() or not routes_file.exists():
        print("❌ Error: OpenFlights data files not found in data/ directory")
        print("   Download from: https://openflights.org/data.html")
        return

    print("Loading airports...")
    airports = load_openflights_airports(airports_file)
    print(f"✓ Loaded {len(airports)} airports")

    results = []

    for max_edges in edge_counts:
        print(f"\nTesting with {max_edges} edges...")
        routes = load_openflights_routes(routes_file, airports, max_routes=max_edges)
        print(f"✓ Loaded {len(routes)} routes")

        # Build graph
        g, metadata = build_airline_graph(airports, routes)
        print(f"✓ Built graph with {g.get_vertex_count()} vertices and {len(g.edges)} edges")
        isolated_removed = metadata.get('isolated_airports_removed', 0)
        print(f"  Isolated airports removed: {isolated_removed}")

        # Run Kruskal
        kruskal = KruskalMST(g)
        mst_result = kruskal.find_mst()
        mst_edges = mst_result['edges']
        mst_weight = mst_result['total_weight']

        original_components = count_components(g.get_vertex_count(), g.edges)
        mst_num_components = count_components(g.get_vertex_count(), mst_edges)

        # A true MST exists only when the graph is connected.
        mst_is_tree = mst_num_components == 1 and len(mst_edges) == g.get_vertex_count() - 1
        expected_msf_edges = g.get_vertex_count() - original_components
        msf_edge_count_ok = len(mst_edges) == expected_msf_edges

        result = {
            'edges': max_edges,
            'vertices': g.get_vertex_count(),
            'isolated_removed': isolated_removed,
            'components': original_components,
            'mst_weight': mst_weight,
            'mst_edges': len(mst_edges),
            'expected_msf_edges': expected_msf_edges,
            'msf_edge_count_ok': msf_edge_count_ok,
            'mst_components': mst_num_components,
            'is_connected': original_components == 1,
            'mst_is_tree': mst_is_tree
        }

        results.append(result)

        print(f"  Original graph: {original_components} components")
        print(
            f"  MSF edges: {len(mst_edges)} (expected {expected_msf_edges}) | "
            f"check: {'OK' if msf_edge_count_ok else 'Mismatch'}"
        )
        if original_components == 1:
            print("  Interpretation: graph is connected, so Kruskal returns one true MST")
        else:
            print(
                "  Interpretation: graph is still disconnected, so Kruskal returns "
                f"a minimum spanning forest over {original_components} clusters"
            )
        print(f"  MST/MSF result: {result['mst_components']} components, weight: {mst_weight:.2f}")

    # Print summary table
    print("\n" + "=" * 132)
    print("CONNECTIVITY ANALYSIS RESULTS")
    print("=" * 132)
    print("-" * 132)
    print(
        f"{'Edges':<10}{'Vertices':<10}{'Iso Removed':<14}{'Orig Comps':<12}"
        f"{'MSF E':<8}{'Exp E':<8}{'E Check':<10}{'Connected':<12}{'MST Tree':<10}{'Weight':<15}"
    )
    print("-" * 132)

    for r in results:
        connected = "Yes" if r['is_connected'] else "No"
        mst_tree = "Yes" if r['mst_is_tree'] else "No"
        e_check = "OK" if r['msf_edge_count_ok'] else "Mismatch"
        print(
            f"{r['edges']:<10}{r['vertices']:<10}{r['isolated_removed']:<14}{r['components']:<12}"
            f"{r['mst_edges']:<8}{r['expected_msf_edges']:<8}{e_check:<10}{connected:<12}{mst_tree:<10}{r['mst_weight']:<15.2f}"
        )
    print("-" * 132)

    # Analysis
    print("\n📊 ANALYSIS:")
    print("- As edge count increases, the original graph becomes less fragmented")
    print("- Isolated airports are removed before analysis (degree = 0)")
    print("- Removing isolated airports alone does not guarantee a single connected graph")
    print("- Airports with routes can still belong to separate disconnected components")
    print("- For disconnected graphs, Kruskal returns a minimum spanning forest (MSF)")
    print("- MSF edge-count rule used for validation: edges = vertices - components")
    print("- A true MST exists only when the original graph is connected")
    print("- This demonstrates how sparse real-world airline data affects MST formation")

    return results


if __name__ == "__main__":
    # Test with increasing edge counts
    # Realistic range for airline data (7698 airports)
    edge_counts = [500, 1000, 2000, 3000, 4000, 5000]
    test_connectivity(edge_counts)