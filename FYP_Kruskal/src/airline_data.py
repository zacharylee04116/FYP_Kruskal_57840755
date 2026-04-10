"""
Airline Data Loader
===================
Load airport and route datasets from OpenFlights format and map to graph.
"""

import csv
import math
from src.graph import Graph
from src.union_find import UnionFind


def haversine_distance(lat1, lon1, lat2, lon2):
    """Compute the great-circle distance (km) between two points."""
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2
         + math.cos(math.radians(lat1))
         * math.cos(math.radians(lat2))
         * math.sin(dlon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def load_openflights_airports(airports_file):
    """Load airports.dat (OpenFlights) and return mapping id->(lat, lon)."""
    airports = {}

    with open(airports_file, newline='', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) < 8:
                continue
            try:
                airport_id = int(row[0])
                lat = float(row[6])
                lon = float(row[7])
                airports[airport_id] = {
                    'name': row[1].strip(),
                    'city': row[2].strip(),
                    'country': row[3].strip(),
                    'lat': lat,
                    'lon': lon,
                }
            except ValueError:
                continue

    return airports


def load_openflights_routes(routes_file, airports, max_routes=10000):
    """Load routes.dat and return filtered route list using existing airports."""
    edges = []
    visited_routes = set()

    with open(routes_file, newline='', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) < 9:
                continue
            if row[3] == '\\N' or row[5] == '\\N':
                continue

            try:
                source_id = int(row[3])
                dest_id = int(row[5])
            except ValueError:
                continue

            if source_id not in airports or dest_id not in airports:
                continue

            if source_id == dest_id:
                continue

            route_key = tuple(sorted((source_id, dest_id)))
            if route_key in visited_routes:
                continue

            visited_routes.add(route_key)

            a1 = airports[source_id]
            a2 = airports[dest_id]
            distance = haversine_distance(a1['lat'], a1['lon'], a2['lat'], a2['lon'])
            edges.append((source_id, dest_id, distance))
            if len(edges) >= max_routes:
                break

    return edges


def build_airline_graph(airports, edges, keep_largest_component=False):
    """Build an indexed graph from airports and route edges.

    Isolated airports (with zero incident routes) are excluded so the
    resulting graph and visualizations focus on the routed network only.

    Args:
        airports (dict): Airport metadata keyed by airport id
        edges (list): Route edges as (source_id, dest_id, distance)
        keep_largest_component (bool): If True, keep only the largest
            connected component to guarantee a connected graph for a true MST.
    """
    connected_airports = set()
    for source_id, dest_id, _ in edges:
        if source_id in airports and dest_id in airports and source_id != dest_id:
            connected_airports.add(source_id)
            connected_airports.add(dest_id)

    airport_ids = sorted(connected_airports)
    id_to_index = {aid: idx for idx, aid in enumerate(airport_ids)}

    g = Graph(len(airport_ids))

    for source_id, dest_id, dist in edges:
        if source_id not in id_to_index or dest_id not in id_to_index:
            continue
        u = id_to_index[source_id]
        v = id_to_index[dest_id]
        g.add_edge(u, v, dist)

    metadata = {
        'airport_ids': airport_ids,
        'id_to_index': id_to_index,
        'isolated_airports_removed': len(airports) - len(airport_ids),
    }

    if not keep_largest_component or g.get_vertex_count() == 0:
        return g, metadata

    uf = UnionFind(g.get_vertex_count())
    for _, u, v in g.edges:
        uf.union(u, v)

    components = uf.get_components()
    largest_component = max(components.values(), key=len)
    largest_set = set(largest_component)

    if len(largest_set) == g.get_vertex_count():
        metadata['components_before_filter'] = len(components)
        metadata['dropped_non_lcc_airports'] = 0
        return g, metadata

    selected_indices = [i for i in range(g.get_vertex_count()) if i in largest_set]
    filtered_airport_ids = [airport_ids[i] for i in selected_indices]
    filtered_id_to_index = {aid: idx for idx, aid in enumerate(filtered_airport_ids)}

    filtered_graph = Graph(len(filtered_airport_ids))
    for weight, u, v in g.edges:
        if u in largest_set and v in largest_set:
            u_airport = airport_ids[u]
            v_airport = airport_ids[v]
            filtered_graph.add_edge(
                filtered_id_to_index[u_airport],
                filtered_id_to_index[v_airport],
                weight,
            )

    metadata = {
        'airport_ids': filtered_airport_ids,
        'id_to_index': filtered_id_to_index,
        'isolated_airports_removed': len(airports) - len(airport_ids),
        'components_before_filter': len(components),
        'dropped_non_lcc_airports': len(airport_ids) - len(filtered_airport_ids),
    }

    return filtered_graph, metadata
