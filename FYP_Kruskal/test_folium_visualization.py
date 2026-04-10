#!/usr/bin/env python3
"""
Folium GIS Mapping Test
=======================
Create interactive world maps showing MST on real geography.
Demonstrates professional engineering visualization.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.airline_data import load_openflights_airports, load_openflights_routes, build_airline_graph
from src.kruskal import KruskalMST
try:
    from src.folium_visualization import create_airline_mst_map, create_comparison_map
    FOLIUM_AVAILABLE = True
except ImportError:
    FOLIUM_AVAILABLE = False
    print("Warning: Folium visualization not available")


def test_folium_visualization(max_edges=2000):
    """Create interactive maps showing MST on world geography."""
    print("FOLIUM GIS VISUALIZATION TEST")
    print("=" * 50)
    
    if not FOLIUM_AVAILABLE:
        print("❌ Folium not installed. Skipping GIS visualization test.")
        print("Install with: pip install folium")
        return None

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
    g, metadata = build_airline_graph(airports, routes)

    print(f"✓ Graph: {g.get_vertex_count()} vertices, {len(g.edges)} edges")

    # Compute MST
    print("Computing MST...")
    kruskal = KruskalMST(g)
    mst_result = kruskal.find_mst()
    mst_edges = mst_result['edges']
    mst_weight = mst_result['total_weight']

    print(f"✓ MST: {len(mst_edges)} edges, weight: {mst_weight:.2f} km")

    # Create MST map
    print("\nCreating MST visualization map...")
    mst_map_file = create_airline_mst_map(airports, mst_edges, metadata)

    # Create comparison map
    print("Creating network comparison map...")
    comparison_map_file = create_comparison_map(airports, routes, mst_edges, metadata)

    print("\n" + "=" * 50)
    print("VISUALIZATION RESULTS")
    print("=" * 50)
    print("✓ Interactive maps created successfully")
    print(f"✓ MST Map: {mst_map_file}")
    print(f"✓ Comparison Map: {comparison_map_file}")
    print("\n📊 MAP FEATURES:")
    print("• Airports shown as markers on world map")
    print("• MST edges shown as red lines")
    print("• Hover for airport names and distances")
    print("• Fullscreen and layer controls")
    print("• Comparison shows original routes vs MST")

    print("\n🎯 PROFESSIONAL IMPACT:")
    print("• Transforms abstract algorithm into real-world tool")
    print("• Geographic problem representation")
    print("• Interactive exploration of results")
    print("• Engineering-quality visualization")

    print("\n💡 TO VIEW MAPS:")
    print("1. Open the HTML files in a web browser")
    print("2. Zoom and pan to explore the network")
    print("3. Toggle layers in comparison map")
    print("4. Include screenshots in final report")

    return {
        'mst_map': mst_map_file,
        'comparison_map': comparison_map_file,
        'airports': len(airports),
        'mst_edges': len(mst_edges),
        'mst_weight': mst_weight
    }


if __name__ == "__main__":
    test_folium_visualization(2000)