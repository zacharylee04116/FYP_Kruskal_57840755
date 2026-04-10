"""
Folium GIS Visualization
========================
Create interactive maps showing MST on real world geography.
Uses latitude/longitude data for professional visualization.
"""

try:
    import folium  # type: ignore[reportMissingImports]
    from folium import plugins  # type: ignore[reportMissingImports]
    FOLIUM_AVAILABLE = True
except ImportError:
    FOLIUM_AVAILABLE = False
    print("Warning: folium not installed. GIS visualization will not work.")
    print("Install with: pip install folium")

import os
from pathlib import Path


def create_airline_mst_map(airports, mst_edges, metadata, output_file="airline_mst_map.html"):
    """Create interactive Folium map showing MST edges on world map."""
    if not FOLIUM_AVAILABLE:
        print("Folium not available. Cannot create map.")
        return None

    m = folium.Map(location=[20, 0], zoom_start=2, tiles='cartodbpositron')
    airport_ids = metadata['airport_ids']

    # Add all airports as small markers
    for airport_id in airport_ids:
        airport = airports[airport_id]
        folium.CircleMarker(
            location=[airport['lat'], airport['lon']],
            radius=2,
            color='blue',
            fill=True,
            fill_color='blue',
            fill_opacity=0.6,
            popup=f"{airport['name']} ({airport['city']}, {airport['country']})"
        ).add_to(m)
    
    # Add MST edges as lines
    for weight, u, v in mst_edges:
        airport_u = airport_ids[u]
        airport_v = airport_ids[v]
        coord_u = (airports[airport_u]['lat'], airports[airport_u]['lon'])
        coord_v = (airports[airport_v]['lat'], airports[airport_v]['lon'])

        folium.PolyLine(
            locations=[coord_u, coord_v],
            color='red',
            weight=2,
            opacity=0.8,
            popup=f"MST Edge: {weight:.1f} km"
        ).add_to(m)

    plugins.Fullscreen().add_to(m)
    folium.LayerControl().add_to(m)
    
    output_path = Path(__file__).parent.parent / 'output' / output_file
    output_path.parent.mkdir(exist_ok=True)
    m.save(str(output_path))

    print(f"Map saved to: {output_path}")
    return str(output_path)


def create_enhanced_mst_map(airports, mst_edges, metadata, output_file="enhanced_mst_map.html"):
    """Create enhanced MST map with color-coding and statistics."""
    if not FOLIUM_AVAILABLE:
        print("Folium not available. Cannot create enhanced map.")
        return None

    m = folium.Map(location=[20, 0], zoom_start=2, tiles='cartodbpositron', control_scale=True)
    airport_ids = metadata['airport_ids']

    # Calculate statistics for color-coding
    if mst_edges:
        weights = [w for w, u, v in mst_edges]
        min_weight = min(weights)
        max_weight = max(weights)
        weight_range = max_weight - min_weight

        def get_edge_color(weight):
            if weight_range == 0:
                return 'red'
            norm = (weight - min_weight) / weight_range
            if norm < 0.33:
                return 'green'
            elif norm < 0.66:
                return 'orange'
            else:
                return 'red'

    # Calculate airport connections
    airport_connections = {}
    for weight, u, v in mst_edges:
        airport_u = airport_ids[u]
        airport_v = airport_ids[v]
        airport_connections[airport_u] = airport_connections.get(airport_u, 0) + 1
        airport_connections[airport_v] = airport_connections.get(airport_v, 0) + 1

    max_connections = max(airport_connections.values()) if airport_connections else 1

    # Add airports with size based on connectivity
    for airport_id in airport_ids:
        airport = airports[airport_id]
        connections = airport_connections.get(airport_id, 0)
        radius = 3 + (connections / max_connections) * 5

        folium.CircleMarker(
            location=[airport['lat'], airport['lon']],
            radius=radius,
            color='blue',
            fill=True,
            fill_color='blue',
            fill_opacity=0.7,
            popup=f"{airport['name']} ({airport['city']}, {airport['country']})"
        ).add_to(m)

    # Add MST edges with color-coding
    for weight, u, v in mst_edges:
        airport_u = airport_ids[u]
        airport_v = airport_ids[v]
        coord_u = (airports[airport_u]['lat'], airports[airport_u]['lon'])
        coord_v = (airports[airport_v]['lat'], airports[airport_v]['lon'])
        color = get_edge_color(weight)

        folium.PolyLine(
            locations=[coord_u, coord_v],
            color=color,
            weight=3,
            opacity=0.8,
            popup=f"MST Edge: {weight:.1f} km"
        ).add_to(m)

    # Add statistics panel
    if mst_edges:
        total_distance = sum(w for w, u, v in mst_edges)
        avg_distance = total_distance / len(mst_edges)
        stats_html = f'''<div style="position: fixed; top: 10px; right: 10px; 
            background: white; padding: 15px; border: 2px solid #333; 
            border-radius: 5px; font-family: Arial; font-size: 12px; z-index: 1000;">
            <h4 style="margin: 0 0 10px 0;">MST Statistics</h4>
            <b>Edges:</b> {len(mst_edges)}<br>
            <b>Total Distance:</b> {total_distance:.0f} km<br>
            <b>Min Edge:</b> {min_weight:.1f} km<br>
            <b>Max Edge:</b> {max_weight:.1f} km<br>
            <b>Average Edge:</b> {avg_distance:.1f} km<br>
            <div style="margin-top: 8px; font-size: 10px; color: #666;">
                <div style="display: inline-block; width: 8px; height: 8px; background: green; margin-right: 4px;"></div>Short<br>
                <div style="display: inline-block; width: 8px; height: 8px; background: orange; margin-right: 4px;"></div>Medium<br>
                <div style="display: inline-block; width: 8px; height: 8px; background: red; margin-right: 4px;"></div>Long
            </div>
        </div>'''
        m.get_root().html.add_child(folium.Element(stats_html))

    plugins.Fullscreen().add_to(m)
    plugins.MousePosition().add_to(m)
    minimap = plugins.MiniMap()
    m.add_child(minimap)

    output_path = Path(__file__).parent.parent / 'output' / output_file
    output_path.parent.mkdir(exist_ok=True)
    m.save(str(output_path))

    print(f"Enhanced MST map saved to: {output_path}")
    return str(output_path)


def create_comparison_map(airports, all_edges, mst_edges, metadata, output_file="airline_graph_comparison_map.html"):
    """Create map showing original network vs MST for comparison."""
    if not FOLIUM_AVAILABLE:
        print("Folium not available. Cannot create comparison map.")
        return None

    m = folium.Map(location=[20, 0], zoom_start=2, tiles='cartodbpositron')
    airport_ids = metadata['airport_ids']

    for airport_id in airport_ids:
        airport = airports[airport_id]
        folium.CircleMarker(
            location=[airport['lat'], airport['lon']],
            radius=3,
            color='black',
            fill=True,
            fill_color='black',
            fill_opacity=0.8,
            popup=f"{airport['name']} ({airport['city']}, {airport['country']})"
        ).add_to(m)

    original_fg = folium.FeatureGroup(name='Original Routes', show=False)
    mst_fg = folium.FeatureGroup(name='MST Routes', show=True)

    for source_id, dest_id, dist in all_edges:
        if source_id in airports and dest_id in airports:
            coord_u = (airports[source_id]['lat'], airports[source_id]['lon'])
            coord_v = (airports[dest_id]['lat'], airports[dest_id]['lon'])

            folium.PolyLine(
                locations=[coord_u, coord_v],
                color='blue',
                weight=1,
                opacity=0.6,
                popup=f"Route: {dist:.1f} km"
            ).add_to(original_fg)

    for weight, u, v in mst_edges:
        airport_u = airport_ids[u]
        airport_v = airport_ids[v]
        coord_u = (airports[airport_u]['lat'], airports[airport_u]['lon'])
        coord_v = (airports[airport_v]['lat'], airports[airport_v]['lon'])

        folium.PolyLine(
            locations=[coord_u, coord_v],
            color='red',
            weight=3,
            opacity=0.9,
            popup=f"MST Edge: {weight:.1f} km"
        ).add_to(mst_fg)

    original_fg.add_to(m)
    mst_fg.add_to(m)

    folium.LayerControl().add_to(m)
    plugins.Fullscreen().add_to(m)

    output_path = Path(__file__).parent.parent / 'output' / output_file
    output_path.parent.mkdir(exist_ok=True)
    m.save(str(output_path))

    print(f"Comparison map saved to: {output_path}")
    return str(output_path)


def create_algorithm_comparison_map(airports, kruskal_edges, prims_edges, metadata, output_file="algorithm_comparison_map.html"):
    """Create map comparing Kruskal vs Prim MST results."""
    if not FOLIUM_AVAILABLE:
        print("Folium not available. Cannot create comparison map.")
        return None

    m = folium.Map(location=[20, 0], zoom_start=2, tiles='cartodbpositron')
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

    kruskal_fg = folium.FeatureGroup(name="Kruskal MST (Red)", show=True)
    prims_fg = folium.FeatureGroup(name="Prim MST (Blue)", show=False)

    prims_formatted = [(w, u, v) for u, v, w in prims_edges]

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

    for weight, u, v in prims_formatted:
        airport_u = airport_ids[u]
        airport_v = airport_ids[v]
        coord_u = (airports[airport_u]['lat'], airports[airport_u]['lon'])
        coord_v = (airports[airport_v]['lat'], airports[airport_v]['lon'])

        folium.PolyLine(
            locations=[coord_u, coord_v],
            color='blue',
            weight=2,
            opacity=0.8,
            popup=f"Prim Edge: {weight:.1f} km"
        ).add_to(prims_fg)

    kruskal_fg.add_to(m)
    prims_fg.add_to(m)

    folium.LayerControl().add_to(m)
    plugins.Fullscreen().add_to(m)

    output_path = Path(__file__).parent.parent / 'output' / output_file
    output_path.parent.mkdir(exist_ok=True)
    m.save(str(output_path))

    print(f"Algorithm comparison map saved to: {output_path}")
    return str(output_path)
