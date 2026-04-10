#!/usr/bin/env python3
"""Quick test of airline data loading."""

import os
from src.airline_data import load_openflights_airports, load_openflights_routes, build_airline_graph
from src.kruskal import KruskalMST

def test_airline():
    airports_file = os.path.join("data", "airports.dat")
    routes_file = os.path.join("data", "routes.dat")

    if not os.path.exists(airports_file) or not os.path.exists(routes_file):
        print("Data files not found")
        return

    print("Loading airports...")
    airports = load_openflights_airports(airports_file)
    print(f"Loaded {len(airports)} airports")

    print("Loading routes...")
    routes = load_openflights_routes(routes_file, airports, max_routes=500)
    print(f"Loaded {len(routes)} routes")

    print("Building graph...")
    g, metadata = build_airline_graph(airports, routes)
    print(f"Graph: {g.get_vertex_count()} vertices, {g.get_edge_count()} edges")

    print("Running Kruskal...")
    mst_solver = KruskalMST(g)
    result = mst_solver.find_mst()
    print(f"MST: {result['total_weight']:.2f} weight, {result['num_edges']} edges")

    print("SUCCESS!")

if __name__ == "__main__":
    test_airline()