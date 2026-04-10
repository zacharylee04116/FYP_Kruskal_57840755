#!/usr/bin/env python3
"""
GIS Visualization Demo
======================
Automatically generates and opens interactive airline MST maps.
Shows Kruskal's algorithm results on real geographic data.
"""

import sys
import webbrowser
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.airline_data import load_openflights_airports, load_openflights_routes, build_airline_graph
from src.kruskal import KruskalMST
from src.prims import PrimsMST
from src.folium_visualization import create_airline_mst_map, create_enhanced_mst_map, create_comparison_map, create_algorithm_comparison_map


def demo_gis_visualization(max_edges=2000):
    """
    Complete GIS visualization demo with automatic map opening.
    """
    print("🚀 GIS VISUALIZATION DEMO")
    print("=" * 50)

    # Load data
    data_dir = Path(__file__).parent / 'data'
    airports_file = data_dir / 'airports.dat'
    routes_file = data_dir / 'routes.dat'

    if not airports_file.exists() or not routes_file.exists():
        print("❌ Error: OpenFlights data files not found")
        return

    print("Loading airline data...")
    airports = load_openflights_airports(airports_file)
    routes = load_openflights_routes(routes_file, airports, max_routes=max_edges)
    g, metadata = build_airline_graph(airports, routes, keep_largest_component=True)

    print(f"✓ Graph: {g.get_vertex_count()} vertices, {len(g.edges)} edges")
    isolated_removed = metadata.get('isolated_airports_removed', 0)
    dropped_non_lcc = metadata.get('dropped_non_lcc_airports', 0)
    if isolated_removed or dropped_non_lcc:
        print(f"✓ Removed isolated airports: {isolated_removed}")
        if dropped_non_lcc:
            print(f"✓ Removed non-main-component airports: {dropped_non_lcc}")

    # Compute MSTs
    print("\nComputing MSTs...")

    # Kruskal's
    kruskal = KruskalMST(g)
    kruskal_result = kruskal.find_mst()
    kruskal_edges = kruskal_result['edges']

    # Prim's
    prims = PrimsMST(g)
    prims_edges = prims.find_mst()

    print(f"✓ Kruskal MST: {len(kruskal_edges)} edges, weight: {kruskal_result['total_weight']:.2f} km")
    print(f"✓ True MST check (edges = V-1): {len(kruskal_edges) == g.get_vertex_count() - 1}")
    print(f"✓ Prim's MST: {len(prims_edges)} edges, weight: {prims.get_mst_weight(prims_edges):.2f} km")

    # Create visualizations
    print("\n🎨 Creating visualizations...")

    # Keep comparison routes aligned with the connected component used for MST.
    kept_airports = set(metadata['airport_ids'])
    routes_in_component = [
        (s, d, dist) for s, d, dist in routes
        if s in kept_airports and d in kept_airports
    ]

    # Enhanced MST map (new feature)
    print("Creating enhanced MST map...")
    enhanced_map_file = create_enhanced_mst_map(airports, kruskal_edges, metadata)

    # Comparison map
    print("Creating network comparison map...")
    comparison_map_file = create_comparison_map(airports, routes_in_component, kruskal_edges, metadata)

    # Algorithm comparison map (new feature)
    print("Creating algorithm comparison map...")
    algo_comparison_file = create_algorithm_comparison_map(airports, kruskal_edges, prims_edges, metadata)

    print("\n" + "=" * 50)
    print("VISUALIZATION RESULTS")
    print("=" * 50)

    # Open maps automatically
    maps_to_open = [
        (enhanced_map_file, "Enhanced MST Map"),
        (comparison_map_file, "Network Comparison"),
        (algo_comparison_file, "Algorithm Comparison")
    ]

    for map_file, description in maps_to_open:
        if map_file:
            print(f"✓ {description}: {map_file}")
            try:
                webbrowser.open(f"file://{map_file}")
                time.sleep(1)  # Brief pause between openings
            except Exception as e:
                print(f"  ⚠️ Could not auto-open {description}: {e}")
        else:
            print(f"❌ Failed to create {description}")

    print("\n" + "=" * 50)
    print("FEATURES DEMONSTRATED")
    print("=" * 50)
    print("• Interactive world map with airport markers")
    print("• MST edges shown as red lines with distance popups")
    print("• Color-coded edges by distance (short/long)")
    print("• Geographic statistics overlay")
    print("• Kruskal vs Prim's algorithm comparison")
    print("• Original network vs MST comparison")
    print("• Fullscreen and layer controls")
    print("\n💡 Click airport markers for details, hover edges for distances!")

    return maps_to_open


def create_algorithm_comparison_map(airports, kruskal_edges, prims_edges, metadata,
                                   output_file="algorithm_comparison_map.html"):
    """
    Create map comparing Kruskal vs Prim's MST results.
    """
    try:
        import folium
        from folium import plugins
    except ImportError:
        print("❌ Folium not available")
        return None

    # Create base map
    m = folium.Map(location=[20, 0], zoom_start=2, tiles='cartodbpositron')

    # Add airports
    airport_ids = metadata['airport_ids']
    for airport_id in airport_ids:
        airport = airports[airport_id]
        folium.CircleMarker(
            location=[airport['lat'], airport['lon']],
            radius=2,
            color='black',
            fill=True,
            fill_color='black',
            fill_opacity=0.6,
            popup=f"{airport['name']} ({airport['city']}, {airport['country']})"
        ).add_to(m)

    # Create feature groups
    kruskal_fg = folium.FeatureGroup(name="Kruskal's MST", show=True)
    prims_fg = folium.FeatureGroup(name="Prim's MST", show=False)

    # Add Kruskal edges (red)
    for weight, u, v in kruskal_edges:
        airport_u = airport_ids[u]
        airport_v = airport_ids[v]
        coord_u = (airports[airport_u]['lat'], airports[airport_u]['lon'])
        coord_v = (airports[airport_v]['lat'], airports[airport_v]['lon'])

        folium.PolyLine(
            locations=[coord_u, coord_v],
            color='red',
            weight=2,
            opacity=0.8,
            popup=f"Kruskal Edge: {weight:.1f} km"
        ).add_to(kruskal_fg)

    # Add Prim's edges (blue)
    for u, v, weight in prims_edges:
        airport_u = airport_ids[u]
        airport_v = airport_ids[v]
        coord_u = (airports[airport_u]['lat'], airports[airport_u]['lon'])
        coord_v = (airports[airport_v]['lat'], airports[airport_v]['lon'])

        folium.PolyLine(
            locations=[coord_u, coord_v],
            color='blue',
            weight=2,
            opacity=0.8,
            popup=f"Prim's Edge: {weight:.1f} km"
        ).add_to(prims_fg)

    # Add layer groups
    kruskal_fg.add_to(m)
    prims_fg.add_to(m)

    # Add controls
    folium.LayerControl().add_to(m)
    plugins.Fullscreen().add_to(m)

    # Save map
    output_path = Path(__file__).parent / 'output' / output_file
    output_path.parent.mkdir(exist_ok=True)
    m.save(str(output_path))

    print(f"✓ Algorithm comparison map saved to: {output_path}")
    return str(output_path)


if __name__ == "__main__":
    # Run demo with default 2000 edges
    demo_gis_visualization(2000)