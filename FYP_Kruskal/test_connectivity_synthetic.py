#!/usr/bin/env python3
"""
Connectivity with Synthetic Edge Bridging
==========================================
Add synthetic edges between disconnected components to form a true single MST.
This demonstrates how to handle sparse real-world data.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.airline_data import load_openflights_airports, load_openflights_routes, build_airline_graph, haversine_distance
from src.kruskal import KruskalMST
from src.union_find import UnionFind


def add_synthetic_bridges(graph, airports, metadata):
    """
    Add synthetic edges between disconnected components.
    Connect each component to its nearest neighbor to form a single tree.
    """
    
    airport_ids = metadata['airport_ids']
    id_to_index = metadata['id_to_index']
    
    # Find all components
    uf = UnionFind(graph.get_vertex_count())
    for w, u, v in graph.edges:
        uf.union(u, v)
    
    components = uf.get_components()
    num_components = len(components)
    
    print(f"\n📊 Found {num_components} disconnected components")
    
    if num_components <= 1:
        print("✓ Graph is already connected!")
        return graph, num_components
    
    # Convert components to airport clusters
    component_list = list(components.values())
    synthetic_edges_added = 0
    
    # For each component, find nearest airport in another component
    for i, comp_a in enumerate(component_list[:-1]):
        best_dist = float('inf')
        best_pair = None
        
        for comp_b in component_list[i+1:]:
            # Find closest pair of airports between components
            for u in comp_a:
                airport_u = airport_ids[u]
                if airport_u not in airports:
                    continue
                    
                for v in comp_b:
                    airport_v = airport_ids[v]
                    if airport_v not in airports:
                        continue
                    
                    dist = haversine_distance(
                        airports[airport_u]['lat'], airports[airport_u]['lon'],
                        airports[airport_v]['lat'], airports[airport_v]['lon']
                    )
                    
                    if dist < best_dist:
                        best_dist = dist
                        best_pair = (u, v, dist)
        
        if best_pair:
            u, v, dist = best_pair
            graph.add_edge(u, v, dist)
            synthetic_edges_added += 1
            print(f"  Added bridge [{i}]→[{i+1}]: {best_dist:.0f} km")
    
    print(f"\n✓ Added {synthetic_edges_added} synthetic bridge edges")
    return graph, num_components


def test_connectivity_with_bridges():
    """Test: start with real routes, add synthetic bridges, compute MST."""
    
    print("=" * 70)
    print("CONNECTIVITY: REAL ROUTES + SYNTHETIC BRIDGES")
    print("=" * 70)
    
    # Load data
    data_dir = Path(__file__).parent / 'data'
    airports_file = data_dir / 'airports.dat'
    routes_file = data_dir / 'routes.dat'
    
    if not airports_file.exists() or not routes_file.exists():
        print("❌ Data files not found")
        return
    
    print("\nLoading airports...")
    airports = load_openflights_airports(airports_file)
    print(f"✓ Loaded {len(airports)} airports")
    
    # Load ALL available routes
    print("Loading all available routes...")
    routes = load_openflights_routes(routes_file, airports, max_routes=100000)
    print(f"✓ Loaded {len(routes)} routes")
    
    g, metadata = build_airline_graph(airports, routes)
    print(f"✓ Graph: {g.get_vertex_count()} vertices, {len(g.edges)} edges")
    
    # Check connectivity before bridges
    print("\n--- BEFORE SYNTHETIC BRIDGES ---")
    uf_before = UnionFind(g.get_vertex_count())
    for w, u, v in g.edges:
        uf_before.union(u, v)
    components_before = uf_before.get_components()
    print(f"Components: {len(components_before)}")
    
    # Add synthetic bridges
    print("\n--- ADDING SYNTHETIC BRIDGES ---")
    g_bridged, initial_components = add_synthetic_bridges(g, airports, metadata)
    
    # Check connectivity after bridges
    print("\n--- AFTER SYNTHETIC BRIDGES ---")
    uf_after = UnionFind(g_bridged.get_vertex_count())
    for w, u, v in g_bridged.edges:
        uf_after.union(u, v)
    components_after = uf_after.get_components()
    print(f"Components: {len(components_after)}")
    
    if len(components_after) == 1:
        print("\n✅ GRAPH IS NOW FULLY CONNECTED!")
    else:
        print(f"\n⚠️  Still {len(components_after)} components (more bridges needed)")
    
    # Run Kruskal on bridged graph
    print("\n--- KRUSKAL'S ALGORITHM ON BRIDGED GRAPH ---")
    kruskal = KruskalMST(g_bridged)
    result = kruskal.find_mst()
    mst_edges = result['edges']
    mst_weight = result['total_weight']
    
    print(f"MST Edges: {len(mst_edges)}")
    print(f"Expected edges for tree: {g_bridged.get_vertex_count() - 1}")
    print(f"MST is a tree: {len(mst_edges) == g_bridged.get_vertex_count() - 1}")
    print(f"Total MST Weight: {mst_weight:.2f} km")
    
    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"Real routes: {len(routes)}")
    print(f"Initial components: {len(components_before)}")
    print(f"Synthetic bridges added: {len(components_before) - len(components_after)}")
    print(f"Final components: {len(components_after)}")
    print(f"MST weight: {mst_weight:.2f} km")
    
    if len(mst_edges) == g_bridged.get_vertex_count() - 1:
        print("\n🎉 Successfully created a SINGLE SPANNING TREE!")
    else:
        print(f"\n⚠️  Created a spanning FOREST with {len(components_after)} trees")


if __name__ == "__main__":
    test_connectivity_with_bridges()
