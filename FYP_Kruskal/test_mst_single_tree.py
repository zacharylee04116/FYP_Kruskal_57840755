#!/usr/bin/env python3
"""
Fast Synthetic Bridge Approach
==============================
Connect all components to the largest one for O(n) performance.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.airline_data import load_openflights_airports, load_openflights_routes, build_airline_graph, haversine_distance
from src.kruskal import KruskalMST
from src.union_find import UnionFind


def add_bridges_to_largest_component(graph, airports, metadata):
    """
    Fast approach: connect each small component to the largest component.
    This reduces computation from O(n²) to O(n).
    """
    
    airport_ids = metadata['airport_ids']
    
    # Find all components
    uf = UnionFind(graph.get_vertex_count())
    for w, u, v in graph.edges:
        uf.union(u, v)
    
    components = uf.get_components()
    num_components = len(components)
    
    print(f"Found {num_components} disconnected components")
    
    if num_components <= 1:
        print("✓ Already connected!")
        return graph, 0
    
    # Find largest component
    largest_comp = max(components.values(), key=len)
    largest_airport_u = None
    for vertex in largest_comp:
        airport_id = airport_ids[vertex]
        if airport_id in airports:
            largest_airport_u = (vertex, airport_id)
            break
    
    if not largest_airport_u:
        return graph, 0
    
    u_idx, u_airport = largest_airport_u
    u_lat, u_lon = airports[u_airport]['lat'], airports[u_airport]['lon']
    
    bridges_added = 0
    
    # For each other component, find its closest airport and bridge to largest
    for comp_idx, component in enumerate(components.values()):
        if component == largest_comp:
            continue
        
        best_dist = float('inf')
        best_v = None
        
        for vertex in component:
            airport_id = airport_ids[vertex]
            if airport_id not in airports:
                continue
            
            v_lat, v_lon = airports[airport_id]['lat'], airports[airport_id]['lon']
            dist = haversine_distance(u_lat, u_lon, v_lat, v_lon)
            
            if dist < best_dist:
                best_dist = dist
                best_v = vertex
        
        if best_v is not None:
            graph.add_edge(u_idx, best_v, best_dist)
            bridges_added += 1
            if bridges_added <= 5:  # Show first 5
                print(f"  Bridge {bridges_added}: component → largest ({best_dist:.0f} km)")
            elif bridges_added == 6:
                print(f"  ... ({num_components - 1 - 5} more bridges)")
    
    return graph, bridges_added


def main():
    print("=" * 70)
    print("SYNTHETIC BRIDGES: FORMING TRUE MST")
    print("=" * 70)
    
    # Load data
    data_dir = Path(__file__).parent / 'data'
    airports_file = data_dir / 'airports.dat'
    routes_file = data_dir / 'routes.dat'
    
    if not airports_file.exists() or not routes_file.exists():
        print("❌ Data files not found")
        return
    
    airports = load_openflights_airports(airports_file)
    routes = load_openflights_routes(routes_file, airports, max_routes=100000)
    g, metadata = build_airline_graph(airports, routes)
    
    print(f"\nGraph: {g.get_vertex_count()} vertices, {len(g.edges)} real edges")
    
    # Before bridges
    uf_before = UnionFind(g.get_vertex_count())
    for w, u, v in g.edges:
        uf_before.union(u, v)
    comps_before = len(uf_before.get_components())
    
    print(f"Connected components (before): {comps_before}")
    
    # Add synthetic bridges
    print("\nAdding synthetic bridges...")
    g_bridged, bridges = add_bridges_to_largest_component(g, airports, metadata)
    
    # After bridges
    uf_after = UnionFind(g_bridged.get_vertex_count())
    for w, u, v in g_bridged.edges:
        uf_after.union(u, v)
    comps_after = len(uf_after.get_components())
    
    print(f"Connected components (after): {comps_after}")
    print(f"Synthetic edges added: {bridges}")
    
    if comps_after == 1:
        print("\n✅ GRAPH IS NOW FULLY CONNECTED!")
    
    # Run Kruskal
    print("\nRunning Kruskal's algorithm...")
    kruskal = KruskalMST(g_bridged)
    result = kruskal.find_mst()
    
    is_tree = len(result['edges']) == g_bridged.get_vertex_count() - 1
    
    print(f"\nMST Results:")
    print(f"  Edges in MST: {len(result['edges'])}")
    print(f"  Expected for tree: {g_bridged.get_vertex_count() - 1}")
    print(f"  Is a spanning tree: {is_tree}")
    print(f"  Total weight: {result['total_weight']:.2f} km")
    
    print("\n" + "=" * 70)
    print("EXPLANATION")
    print("=" * 70)
    print(f"""
The OpenFlights dataset has {comps_before} isolated airport clusters.

With REAL routes only: MST is a FOREST with {comps_before} trees
With SYNTHETIC bridges: MST becomes ONE TREE with {g_bridged.get_vertex_count() - 1} edges

The synthetic edges represent the MINIMUM infrastructure (bridges) needed
to connect all airport clusters into a single network.

Real routes cost: {len(g.edges)} connections
Synthetic bridges needed: {bridges}
Total for connectivity: {len(g.edges) + bridges}

This shows the practical challenge of building global airline networks!
""")


if __name__ == "__main__":
    main()
